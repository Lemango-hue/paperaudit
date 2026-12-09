"""One review dossier per paper folder.

A paper folder holds paper.pdf and, when available, data/, supplements/, code and a README.
The dossier has the sections the hackathon asks for:

  summary · main claims · evidence check · data and code check · reporting gaps
  (documented problems kept apart from missing information) · questions for the authors ·
  recommendation with a confidence level

Every finding carries a citation built from the source itself (paper id, page, section, sentence id,
table/figure; or file, sheet, row and column for data; or file and line for code). Nothing is cited
that the system did not read: quotes are verbatim and data locations are the cells that hold the number.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from .analysis import recompute
from .data import DataBundle, claim_numbers, find_conflicts, find_support, find_swaps, load_data
from .ingest import figure_refs, label_of, load
from .llm import LLM, make_llm, warn
from .model import ClaimAudit, Document, Kind, Sentence, Verdict
from .pipeline import audit

VERDICTS = ("Supported", "Partially supported", "Not supported", "Cannot be assessed")


# ----------------------------------------------------------------- citations

def cite_sentence(pid: str, doc: Document, sid: str, file: str = "paper.pdf") -> str:
    s = doc.get(sid)
    if not s:
        return f"[{pid} · {file} · {sid}]"
    parts = [pid, file, f"p. {s.page}", s.section]
    lab = label_of(s.text) if s.kind in (Kind.TABLE, Kind.CAPTION) else ""
    if lab:
        parts.append(lab.capitalize())
    parts.append(f"sentence {sid}")
    return "[" + " · ".join(parts) + "]"


def cite_data(pid: str, where: str) -> str:
    return f"[{pid} · {where}]"


# ----------------------------------------------------------------- per-claim result

@dataclass
class ClaimCheck:
    n: int
    claim: str
    type: str
    stated_at: list[str]                 # citations of where the paper states it
    verdict: str                         # one of VERDICTS
    rationale: str
    evidence: list[dict] = field(default_factory=list)   # {"quote", "cite", "role"}
    data: list[dict] = field(default_factory=list)       # {"number", "cite", "how"}
    issues: list[str] = field(default_factory=list)
    raw_verdict: str = ""
    recomputed: dict | None = None                        # redo-the-analysis result, when attempted
    status: str = ""                                      # one of STATUSES, set once every check is in
    basis: str = ""                                       # where the status comes from (BASES)
    status_detail: str = ""                               # why the status differs from the verdict, if it does
    notes: list[str] = field(default_factory=list)        # context that changes nothing (a figure only redrawn)
    found_elsewhere: list[str] = field(default_factory=list)  # "not found" numbers that other sentences of the paper hold
    figure_checks: list[dict] = field(default_factory=list)  # what the figure shows, read from the page image


# the words of the hackathon's data page: each claim "verified, contradicted, or impossible to assess"
# the hackathon's three labels. A claim only part of which the evidence checks is CANNOT BE ASSESSED as a whole:
# its detail says "verified in part: ..." (what was checked, and that the rest could not be)
STATUS_OF = {"Supported": "VERIFIED", "Partially supported": "CANNOT BE ASSESSED",
             "Not supported": "CONTRADICTED", "Cannot be assessed": "CANNOT BE ASSESSED"}
STATUSES = ("VERIFIED", "CONTRADICTED", "CANNOT BE ASSESSED")
_IN_PART = "VERIFIED (in part)"  # an intermediate status, never shown: see _status
IN_PART_NOTE = "verified in part"  # how a status detail of such a claim starts
_STATUS4 = {"Supported": "VERIFIED", "Partially supported": _IN_PART, "Not supported": "CONTRADICTED",
            "Cannot be assessed": "CANNOT BE ASSESSED"}
NOT_REVIEWABLE = "Cannot be assessed (not reviewable)"
# the text check (the verdict) in words, shown when the status says something else (statistics, a correction)
_TEXT_CHECK = {"Supported": "the passages state the claim", "Partially supported": "the passages back part of the claim",
               "Not supported": "the paper's evidence contradicts the claim",
               "Cannot be assessed": "the tool found no passage or data that backs the claim"}
_MIN_SENTENCES = 20  # fewer readable sentences of text than this is not a paper that could be reviewed

_TRANSCRIBED = re.compile(r"extract|transcrib|from (?:the )?(?:publication|paper|figure|table)", re.I)


def transcribed_files(pid: str, files, sources: dict) -> set[str]:
    """Data files that sources.csv marks as taken from the paper itself (its own tables or figure captions)."""
    out = set()
    for rel in files:
        src = sources.get(f"{pid}/{rel}")
        if src and _TRANSCRIBED.search(src.get("material_type", "") + " " + src.get("description", "")):
            out.add(rel)
    return out


def _stated_sids(c: "ClaimCheck") -> set[str]:
    return {m.group(1) for s in c.stated_at for m in [re.search(r"sentence (\S+?)\]$", s)] if m}


def claim_status(c: "ClaimCheck", stat_hits: list[tuple] | None = None,
                 corrected: dict | None = None) -> tuple[str, str, str]:
    """(status, basis, detail) of one claim. stat_hits: (Stat, script path) of major statistics that do not add up
    in the very sentence that states the claim; they make it CONTRADICTED whatever the verdict says."""
    hits = [{"script": script} for _, script in stat_hits] if stat_hits else None
    return _status(c.__dict__, hits, corrected)


# ----------------------------------------------------------------- what counts as evidence for the status

CIRCULAR = "the paper states this; the tool found nothing independent in the paper or its data to check it against"
# a speculative explanation or hedge: the paper offers it, it does not show it
_SPECULATIVE = re.compile(r"\b(most likely explanation|likely explanation|may|might|probably|possibly|presumably|"
                          r"suggests?|suggesting|we speculate|speculat\w*)\b", re.I)
_REF_MARK = re.compile(r"\(\s*\d{1,3}(?:\s*[,–-]\s*\d{1,3})*\s*\)|\[\s*\d{1,3}(?:\s*[,–-]\s*\d{1,3})*\s*\]")
_GENERIC_TERMS = {"table", "figure", "fig", "data", "show", "shown", "result", "study", "also", "however", "these",
                  "those", "which", "using", "use", "between", "among", "within", "other", "each", "both", "than",
                  # qualifiers say how much, not what about ("strongly upregulated", "a strong signature")
                  "strong", "large", "small", "many", "most"}


# OCR misreadings of "βA4" (the beta-amyloid peptide) in scanned papers: 13A4, 8A4, 83A4, 3A4, BA4, ,BA4, ,A4, (A4,
# /A4, fA4, flA4, SA4, j'A4; and β itself read as ß. All of them are one term, "betaA4"
_BETA_A4 = re.compile(r"(?:(?<![A-Za-z0-9])(?:13|83|8|3)|,\s?\(?B?|(?<![A-Za-z])(?:B|fl|f|S)|/|j'|\()A4(?![0-9])")


def _norm_ocr(text: str) -> str:
    t = re.sub(r"[βß]", "beta", text or "")
    t = _BETA_A4.sub(" betaA4", t)
    return re.sub(r"\bbound\b", "bind", t, flags=re.I)  # "ApoE bound the peptide" binds it


def _key_terms(text: str) -> set[str]:
    """Content words of four letters or more, and three-letter acronyms (GBM, DEG, CSF), stemmed."""
    from .retrieve import stem, tokens

    t = _REF_MARK.sub(" ", _norm_ocr(text))
    acr = {stem(w.lower()) for w in re.findall(r"\b([A-Z]{3})s?\b", t)}
    return {x for x in tokens(t) if (len(x) >= 4 or x in acr) and x not in _GENERIC_TERMS
            and not re.fullmatch(r"[\d.%-]+", x)}


# a figure as written: 2377, 360,000, 17.7, 0.50, 60% (a percentage is never the same figure as a count)
_FIGURE = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(\s?%)?(?!\d)")


def _figures(text: str) -> dict[str, set[str]]:
    """The figures of a text that identify a result, each with the key terms of the sentence that holds it: a
    percentage; a decimal with two or more significant digits
    (17.7, 0.50; not 0.001); a whole number of 20 or more that is not a year. Never a reference marker, a CI level
    ("95% CI"), a part of a label or range ("1-40", "12-28") or a multiplier ("10-fold"). Decimals keep their
    written form: 2.60 is not the figure 2.6."""
    t = _REF_MARK.sub(lambda m: " " * len(m.group(0)), _norm_ocr(text or ""))
    out: dict[str, set[str]] = {}
    for sent in re.split(r"(?<=[.!?;])\s+(?=[A-Z(])", t):
        for m in _FIGURE.finditer(sent):
            num, pct = m.group(1), bool(m.group(2))
            after, before = sent[m.end():m.end() + 14], sent[max(0, m.start() - 2):m.start()]
            if pct:
                if re.match(r"\s?%?\s*(?:CI\b|confidence)", after, re.I):
                    continue
                tok = f"{float(num.replace(',', '')):g}%"  # 12% and 12.0% are one percentage
            elif "." in num:
                if len(num.replace(".", "").lstrip("0")) < 2:
                    continue
                tok = num
            else:
                v = int(num.replace(",", ""))
                # a small count is a figure only with what it counts right after it ("18 loci", "18 SNPs"), never
                # as a label ("Table 3", "model 2", "stage 4") or the number of a list
                lead = sent[max(0, m.start() - 16):m.start()]
                small = (2 <= v < 20 and re.match(r"\s[A-Za-z][a-z-]{2,}", after)
                         and not re.match(r"\s(?:iteration|time|fold|replicate|repeat|repetition|cycle|round|run|"
                                          r"step|second|sec|minute|min|hour|day|week|month|year|µ|mg|ml|kg|cm|mm)",
                                          after, re.I)
                         and not re.search(r"(?:table|fig\w*|model|stage|grade|type|section|panel|lane|group|day|week|"
                                           r"month|year|exon|intron|chromosome|claim|step|part|phase|version|no)\.?\s*$",
                                           lead, re.I))
                if (v < 20 and not small) or 1900 <= v <= 2100 or re.match(r"[-–]\w", after) \
                        or re.search(r"\w[-–]$", before):
                    continue
                tok = num.replace(",", "")
            out.setdefault(tok, set()).update(_key_terms(sent))
    return out


def _key_numbers(text: str) -> set[str]:
    """The figures of a text that identify a result (see _figures)."""
    return set(_figures(text))


def _restates(claim: str, quote: str) -> bool:
    """Does the passage state the same thing as the claim (the abstract's sentence again in the results, or the
    claim with a clause added)? A repetition is not a check of it."""
    a, b = (re.sub(r"\W+", " ", _norm_ocr(x)).strip().lower() for x in (claim, quote))
    if not a or not b:
        return False
    if min(len(a), len(b)) >= 40 and (a in b or b in a):
        return True
    from .retrieve import tokens

    ta, tb = set(tokens(a)), set(tokens(b))
    return bool(ta and tb) and len(ta & tb) / len(ta | tb) >= 0.8


def _sid_pos(sid: str) -> tuple[int, int] | None:
    m = re.fullmatch(r"p(\d+)\.s(\d+)", sid or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def peer_context(claims: list) -> dict:
    """What independent_evidence needs to know about the other claims of the same paper: where each is stated and
    how many claims use each key term."""
    from collections import Counter

    claims = [c.__dict__ if isinstance(c, ClaimCheck) else c for c in claims]
    df = Counter(t for c in claims for t in _key_terms(c.get("claim", "")))
    sids = {c.get("n"): {m.group(1) for s in c.get("stated_at") or [] for m in [_SID.search(s)] if m} for c in claims}
    return {"df": df, "sids": sids, "n": len(claims), "texts": {c.get("n"): c.get("claim", "") for c in claims}}


def _restating_sids(c: dict, peers: dict | None) -> set[str]:
    """Sentences of the other claims of the paper that state the same thing as this one (the abstract's sentence
    and the results sentence that repeats it): a repetition, not a check."""
    peers = peers or {}
    out = set()
    for n, text in (peers.get("texts") or {}).items():
        if n != c.get("n") and _restates(c.get("claim", ""), text):
            out |= (peers.get("sids") or {}).get(n, set())
    return out


def _same_sentence(a: str, b: str) -> bool:
    """Do two citations point at the same sentence of the same file (pages may have been corrected since)?"""
    ma, mb = _SID.search(a or ""), _SID.search(b or "")
    if not ma or not mb or ma.group(1) != mb.group(1):
        return False
    fa, fb = (a.split(" · ") + ["", ""])[1], (b.split(" · ") + ["", ""])[1]
    return fa == fb


def _is_own_sentence(c: dict, e: dict) -> bool:
    norm = lambda t: re.sub(r"\W+", " ", t or "").strip().lower()  # noqa: E731
    return (any(_same_sentence(e.get("cite", ""), s) for s in c.get("stated_at") or [])
            or norm(e.get("quote")) == norm(c.get("claim")))


def _is_table_row(e: dict) -> bool:
    """A quote that is a row of one of the paper's tables (main or supplementary), not running text."""
    q = e.get("quote", "")
    return bool(re.search(r"·\s*(?:Supplementary\s+)?Table\s+\w+\s*·", e.get("cite", "")) or q.startswith("Table row")
                or (q.count(" | ") >= 1 and len(q) < 400 and re.search(r"\d", q)))


def independent_evidence(c: dict, peers: dict | None = None) -> list[dict]:
    """Backing passages other than the sentence that states the claim. A claim with figures (see _figures) needs a
    passage that holds one of them with two of the claim's key terms around it in both texts; a claim without
    figures, a passage sharing three key terms (one of them a term no other claim of the paper uses, when it has
    such terms). Never independent: the claim's own sentence, a passage that restates the claim (the abstract's
    sentence again in the results), nor the sentence of another extracted claim right next to it (claims of one
    paragraph do not check each other). peers: peer_context() of the paper's claims."""
    claim = c.get("claim", "")
    terms, figs = _key_terms(claim), _figures(claim)
    peers = peers or {}
    near = set()
    own = [p for p in (_sid_pos(s) for s in _stated_sids_of(c)) if p]
    for n, sids in (peers.get("sids") or {}).items():
        if n == c.get("n"):
            continue
        for s in sids:
            p = _sid_pos(s)
            if p and any(p[0] == o[0] and abs(p[1] - o[1]) <= 2 for o in own):
                near.add(s)
    df = peers.get("df") or {}
    distinct = {t for t in terms if df.get(t, 0) <= 1} if df else set()
    # a term used by at most a quarter of the paper's claims says what this passage is about ("IDH1"); "neurons" in
    # a single-cell paper does not
    rare = max(2, 0.25 * (peers.get("n") or 0))
    near |= _restating_sids(c, peers)
    out = []
    for e in c.get("evidence") or []:
        if not str(e.get("role", "")).startswith(("supports", "reports")) or _is_own_sentence(c, e):
            continue
        if e.get("found_by") == "full-paper look":  # checked when it was added: another part of the paper shows it
            out.append(e)
            continue
        q = e.get("quote", "")
        m = _SID.search(e.get("cite", ""))
        # a neighbouring claim's sentence does not check this claim (one paragraph repeating itself), except the
        # figures behind a claim that gives none: "unpaid workers were more often women" is shown by the next
        # sentence's "58.0% vs. 48.8%" (a measured result, in the results or a table), never by another wording
        quantified = (not figs and c.get("type", "result") in ("result", "comparison")
                      and not _INTERP.search(c.get("claim", "")) and bool(_figures(q) or _PVAL.search(q))
                      and not (m and m.group(1) in _restating_sids(c, peers))
                      and (re.search(r"·\s*(?:results?|body)\b", e.get("cite", ""), re.I) or _is_table_row(e)))
        if m and m.group(1) in near and not quantified:
            continue
        # a claim whose only figures are small counts ("18 risk alleles") is checked by its words like a claim without
        # figures; the count is one more way to match, never a requirement
        counts_only = figs and all(f.isdigit() and int(f) < 20 for f in figs)
        if counts_only and len(terms & _key_terms(q)) >= 3 and (not distinct or terms & _key_terms(q) & distinct):
            out.append(e)
            continue
        if figs:
            qf = _figures(q)
            row = _is_table_row(e)
            if row:  # a table's column of percentages prints "58.0", the text "58.0%": one figure
                for k in list(qf):
                    if not k.endswith("%"):
                        try:
                            qf.setdefault(f"{float(k):g}%", set()).update(qf[k])
                        except ValueError:
                            pass
            both = figs.keys() & qf.keys()
            around = set().union(*(figs[f] & qf[f] for f in both)) if both else set()
            # one figure of a claim that gives several ("20%" of a stage breakdown) is easily met by chance: then three
            # shared terms, not two; a table row has few words: its label naming what the claim names is enough
            need = 2 if len(figs) == 1 else 3
            if row:
                need = 1
            if len(both) >= 2 and around:  # two of the claim's figures together, about the same thing
                out.append(e)
            elif any(len(figs[f] & qf[f]) >= need and (not df or any(df.get(t, 0) <= rare for t in figs[f] & qf[f]))
                     for f in both):
                out.append(e)
            continue
        # a claim without figures is checked by words: never by a methods sentence or a figure legend (they say how
        # it was done, not what came out), nor by a table's header row (labels, no data)
        cite = e.get("cite", "")
        if (re.search(r"·\s*methods?\b", cite, re.I) or re.search(r"·\s*(?:Figure|Fig\.?)\s*\w", cite)
                or re.match(r"\s*(?:Extended Data )?Fig(?:ure|\.)?\s*\d+\s*[|.]", q)
                or (q.startswith("Table row") and not re.search(r"\d", q.split(":", 1)[-1]))):
            continue
        shared = terms & _key_terms(q)
        if len(shared) >= 3 and (not distinct or shared & distinct):
            out.append(e)
        elif quantified and (len(shared) >= 3 or (len(shared) >= 2 and (not distinct or shared & distinct))):
            out.append(e)  # a measured result about the things the claim names
    return out


_PVAL = re.compile(r"\b[pP]\s*[<=≤]\s*0?\.\d+|\b(?:a?OR|a?PR|HR|RR|CI)\b\s*[:=(]?\s*\d")


def _stated_sids_of(c: dict) -> set[str]:
    return {m.group(1) for s in c.get("stated_at") or [] for m in [_SID.search(s)] if m}


def _data_backing(c: dict) -> list[dict]:
    return [x for x in c.get("data") or [] if not str(x.get("how", "")).startswith("conflict")]


def _one_row_figures(c: dict) -> str:
    """When every figure of the claim (two or more) is a cell of one and the same data row: that row ("" else)."""
    from .data import claim_numbers

    nums = [(v, dec, pct, shown) for v, dec, pct, shown in claim_numbers(c.get("claim", ""))
            if pct or dec or abs(v) >= 10]
    cells = [x for x in c.get("data") or [] if x.get("how") == "cell"]
    rows = {m.group(1) for x in cells for m in [re.search(r"\[[^·]*·\s*(.+?, row \d+)", x.get("cite", ""))] if m}
    if len(nums) < 2 or len(rows) != 1 or len(cells) < len(nums):
        return ""
    have = []
    for x in cells:
        try:
            have.append(float(str(x.get("number", "")).rstrip("%").replace(",", "")))
        except ValueError:
            pass
    if all(any(abs(h - v) <= 0.5 * 10 ** -dec + 1e-9 for h in have) for v, dec, pct, _ in nums):
        return next(iter(rows))
    return ""


_PARTIAL_WHY = ("Related passages found, but they do not cover every part of the claim.",
                "Only part of the claim is backed by the cited evidence.")


def _status_kind(c: dict, peers: dict | None = None) -> str:
    """Which rule of _status sets the claim's status: "figures in one row", "circular", or ""."""
    if c.get("verdict") == "Partially supported" and not any(
            str(i).startswith(("Causal wording", "Absolute wording")) for i in c.get("issues") or []) \
            and _one_row_figures(c):
        return "figures in one row"
    if c.get("verdict") in ("Supported", "Partially supported") and not _data_backing(c) and (
            not independent_evidence(c, peers) or _SPECULATIVE.search(c.get("claim", ""))):
        return "circular"
    return ""


_ASSOC = re.compile(r"\b(assoc\w*|significan\w*|odds ratio|risk|differ\w*|over-?represent\w*|enrich\w*|"
                    r"increased frequency|higher frequency)\b", re.I)


def _term_pattern(term: str) -> re.Pattern | None:
    """A pattern for a data row label that names something specific ("E4": e4, ε4, epsilon 4, APOE4, APOE-e4,
    APOEe4); None for a generic label (it must hold letters and a digit)."""
    t = term.strip().lower()
    m = re.fullmatch(r"([a-z]{1,4})[-\s]?(\d{1,3})", t)
    if not m:
        return None
    return re.compile(rf"(?<![a-z0-9])(?:[a-z]{{2,6}}[-\s]?)?{m.group(1)}[-\s]?{m.group(2)}(?![0-9])")


def _norm_terms(text: str) -> str:
    t = text.lower().replace("ε", "e").replace("є", "e")
    return re.sub(r"epsilon[-\s]*", "e", t)


def _stat_backing_of(d: dict) -> dict[int, list[dict]]:
    """claim n -> consistent statistics recomputed from the data (P < 0.05) about a row label that the claim names,
    for a claim that states an association or a significant difference (not the absence of one)."""
    from .stats import NULL_FINDING

    out: dict[int, list[dict]] = {}
    for e in (d.get("data_and_code_check") or {}).get("statistics", []):
        where = {m.group(1) for x in [e.get("cite", "")] + list(e.get("also_at") or []) for m in [_SID.search(x)] if m}
        if e.get("kind") == "two-means" and e.get("consistent") and where:
            # the P of two means ± SD, redone from the very sentence that states the claim
            for c in d.get("claims") or []:
                if where & _stated_sids_of(c):
                    out.setdefault(c["n"], []).append(e)
            continue
        if not e.get("consistent") or not e.get("term"):
            continue
        pat = _term_pattern(e["term"])
        mp = re.search(r"P = ([\d.]+(?:e[-+]?\d+)?)", e.get("recomputed") or e.get("what", ""))
        if pat is None or not mp or float(mp.group(1)) >= 0.05:
            continue
        for c in d.get("claims") or []:
            text = c.get("claim", "")
            if pat.search(_norm_terms(text)) and _ASSOC.search(text) and not NULL_FINDING.search(text):
                out.setdefault(c["n"], []).append(e)
    return out


_SID = re.compile(r"sentence (\S+?)\]$")
_RESTS = re.compile(r"^Rests on (.+?), which a published correction changes")
_DATA_FILE = re.compile(r"[\w./-]+\.(?:csv|tsv|txt|xlsx?|json|rda|rds)\b", re.I)
_FILE_REF = re.compile(r"(fig(?:ure)?|tab(?:le)?)[_\s.-]*(s?\d+)([a-z])?(?![a-z0-9])")
_CORR_REF = re.compile(r"\b(fig(?:ure)?s?|tables?)\.?\s*(s?\d+)([A-Za-z])?\b(?:,?\s*panels?\s+([A-Za-z])\b)?", re.I)


def _ref_label(ref: str) -> str:
    """How a reference is written for the reader: "table s2" is "supplementary table 2"."""
    m = re.fullmatch(r"(table|figure) s(\d+)", ref)
    return f"supplementary {m.group(1)} {m.group(2)}" if m else ref


def _ref_key(label: str) -> str:
    m = re.fullmatch(r"supplementary (table|figure) (\d+)", label.strip())
    return f"{m.group(1)} s{m.group(2)}" if m else label.strip()


def _corr_ref_name(m: re.Match) -> str:
    """'table 2' / 'figure 1' of a _CORR_REF match; "Supplementary Table 2" is table s2, as in figure_refs."""
    kind = "table" if m.group(1).lower().startswith("tab") else "figure"
    num = m.group(2).lower()
    if re.search(r"supplementary\s+$", m.string[max(0, m.start() - 16):m.start()], re.I) and not num.startswith("s"):
        num = "s" + num
    return f"{kind} {num}"


ROUGH = "statistics recomputed (rough check)"


def _rough_words(reason: str, claim: str) -> str:
    """How a recomputation that assumes independent observations is worded: a rough check, never a reproduction."""
    what = "the published P" if re.search(r"\b[Pp]\s*[<=>≤≥]", claim or "") else "the published result"
    # same direction only: a rough P (2.9e-12) is far from the published one (0.014) and never "matches" it
    return (f"rough check assuming independent observations ({reason}); points the same way as, but does not "
            f"reproduce, {what}")


def _status(c: dict, hits: list[dict] | None = None, corrected: dict | None = None,
            backing: list[dict] | None = None, peers: dict | None = None) -> tuple[str, str, str]:
    """(status, basis, detail) of one claim in the hackathon's three labels: a claim verified only in part is
    CANNOT BE ASSESSED as a whole, its detail saying what part was verified (see _status4)."""
    status, basis, detail = _status4(c, hits, corrected, backing, peers)
    fp = c.get("fullpaper")  # the part-by-part look over the whole paper (fullpaper.py) has the last word on the text
    if fp and status != "CONTRADICTED":
        if fp == "all":
            if status != "VERIFIED" or str(basis) in ("text only", "no evidence found", "figure only"):
                basis = "shown elsewhere in the paper"
            status = "VERIFIED"
            detail = detail if str(basis) != "shown elsewhere in the paper" else "every part of it is shown elsewhere in the paper"
        elif fp == "some":
            status = _IN_PART
            detail = (f"shown elsewhere in the paper: {c.get('fullpaper_shown', '')}; not shown: "
                      f"{c.get('fullpaper_missing', '') or 'the rest'}")
        elif fp == "none" and status in ("VERIFIED", _IN_PART):
            status, detail = "CANNOT BE ASSESSED", CIRCULAR
    if status == _IN_PART:
        status = "CANNOT BE ASSESSED"
        detail = f"{IN_PART_NOTE}: " + (detail or "the evidence backs only part of the claim; the rest could not be "
                                                  "checked")
    return status, basis, detail


def is_in_part(c: dict) -> bool:
    return str(c.get("status_detail") or "").startswith(IN_PART_NOTE)


def _status4(c: dict, hits: list[dict] | None = None, corrected: dict | None = None,
             backing: list[dict] | None = None, peers: dict | None = None) -> tuple[str, str, str]:
    """(status, basis, detail) of one claim of a dossier dict (see claim_status). corrected: what a published
    correction changes, {"figure 1": {"a"}} (an empty set: the whole figure or table). backing: consistent
    statistics recomputed from the data about what the claim names (see _stat_backing_of). peers: peer_context()
    of the paper's claims."""
    if hits:
        script = next((h.get("script") for h in hits if h.get("script")), "")
        where = f"see {script}" if script else "see the statistics in the data and code check"
        return "CONTRADICTED", "statistics recomputed", f"internal statistics do not add up — {where}"
    status = _STATUS4.get(c.get("verdict", ""), "CANNOT BE ASSESSED")
    if backing and status != "CONTRADICTED":
        e = next((x for x in backing if not x.get("rough")), backing[0])
        if e.get("rough"):  # counts of alleles, or of related persons, taken as independent observations
            detail = _rough_words(e["rough"], c.get("claim", "")) + f": {e.get('what', '')}"
            basis = ROUGH
        else:
            detail = f"the statistics recomputed from the data back it: {e.get('what', '')}"
            basis = "statistics recomputed"
        detail += f" ({e['script']})" if e.get("script") else ""
        for r in (x for x in c.get("data") or [] if x.get("how") == "recomputed" and x.get("rough")):
            m = re.search(r"·\s*([^·\]]*recomputed: P = [^\]]+)\]?$", r.get("cite", ""))
            detail += (f"; and {r.get('number', '')} consistent with a rough recomputation"
                       + (f" ({m.group(1).strip()})" if m else ""))
        return _corrected_status(c, "VERIFIED", basis, detail, corrected)
    kind = _status_kind(c, peers)
    data, evidence = c.get("data") or [], c.get("evidence") or []
    hows = [str(d.get("how", "")) for d in data]
    rough = [d for d in data if d.get("how") == "recomputed" and d.get("rough")]
    if rough and len(rough) == hows.count("recomputed"):
        basis = ROUGH
    elif any(h == "recomputed" for h in hows):
        basis = "recomputed from data"
    elif data:
        basis = "paper's own transcription" if all(d.get("transcription") for d in data) else "data cell"
    elif evidence:
        figs = [e for e in evidence if re.search(r"· Fig(?:ure|\.)?\s*\w", e.get("cite", ""), re.I)]
        basis = "figure only" if len(figs) == len(evidence) else "text only"
    elif c.get("raw_verdict") == "cited_external":
        basis = "cited prior work"
    else:
        basis = "no evidence found"
    detail = ""
    if kind == "figures in one row":  # every figure of the claim is in the data row that backs it (fix of 7 Dec)
        status = "VERIFIED"
        detail = f"every figure of the claim is in one data row ({_one_row_figures(c)})"
    elif kind == "circular" and status == "VERIFIED" and _figure_says(c) == "supports":
        # only its own sentence states it, but the figure it rests on, read from the image, shows it
        f = next(x for x in c.get("figure_checks") or [] if x.get("verdict") == "supports")
        status, basis = "VERIFIED", "figure read from the image"
        detail = f"{f['figure']} shows it: {f['seen']}" if f.get("seen") else f"{f['figure']} shows it"
    elif kind == "circular":  # only its own sentence (or a hedge without data): nothing was checked
        status, detail = "CANNOT BE ASSESSED", CIRCULAR
    elif status == "VERIFIED" and basis in ("data cell", "paper's own transcription") \
            and (left := _figures_unbacked(c, peers)):
        # the data back one figure of the claim ("73 fields"), its headline figure ("20.3%") rests on its own
        # sentence only: verified in part, never VERIFIED
        status = _IN_PART
        backed = ", ".join(dict.fromkeys(str(x.get("number", "")) for x in data if x.get("number")))
        detail = (f"the data back {backed or 'part of it'}; {', '.join(left)} "
                  f"{'is' if len(left) == 1 else 'are'} stated only in the claim's own sentence")
    elif basis == ROUGH:
        r = rough[0]
        m = re.search(r"·\s*([^·\]]*recomputed: P = [^\]]+)\]?$", r.get("cite", ""))
        detail = (_rough_words(r["rough"], c.get("claim", "")) + f": {r.get('number', '')} consistent with a rough "
                  "recomputation" + (f" ({m.group(1).strip()})" if m else ""))
    return _corrected_status(c, status, basis, detail, corrected)


def _same_figure(fig: str, number: str) -> bool:
    a, b = fig.replace(",", "").strip(), str(number).replace(",", "").replace(" ", "").strip()
    try:
        return float(a.rstrip("%")) == float(b.rstrip("%"))
    except ValueError:
        return a == b


def _figures_unbacked(c: dict, peers: dict | None = None) -> list[str]:
    """Figures of the claim (see _figures) that neither a data citation nor an independent passage holds."""
    figs = list(_figures(c.get("claim", "")))
    if not figs:
        return []
    data_nums = [str(x.get("number", "")) for x in c.get("data") or [] if x.get("number")]
    quotes = " ".join(e.get("quote", "") for e in independent_evidence(c, peers))
    qfigs = set(_figures(quotes))
    return [f for f in figs if not any(_same_figure(f, n) for n in data_nums) and f not in qfigs]


def _figure_says(c: dict) -> str:
    """'supports' when a figure read from the image supports the claim, none contradicts it, and every figure the
    claim gives (17.7, 60%) is among the values read off it."""
    v = [x.get("verdict") for x in c.get("figure_checks") or []]
    if "contradicts" in v or "supports" not in v:
        return "contradicts" if "contradicts" in v else ""
    nums = _num_of(c.get("claim", ""))
    seen = set().union(*(_num_of(x.get("seen", "")) for x in c["figure_checks"] if x.get("verdict") == "supports"))
    return "supports" if nums <= seen else ""


def _corrected_status(c: dict, status: str, basis: str, detail: str, corrected: dict | None) -> tuple[str, str, str]:
    """A claim that rests on a figure or table whose numbers a published correction changes: never a clean
    VERIFIED (a correction that only redraws a figure is a note on the claim, not a reason)."""
    data = c.get("data") or []
    refs = [_ref_key(r) for i in c.get("issues") or [] for m in [_RESTS.match(i)] if m for r in m.group(1).split(", ")]
    if refs and status in ("VERIFIED", _IN_PART):  # a corrected figure or table: never a clean VERIFIED
        status = _IN_PART
        detail = f"rests on {', '.join(dict.fromkeys(_ref_label(r) for r in refs))}, changed by a published correction"
        if data and _uses_corrected(data, set(refs), corrected or {}):
            basis += " (pre-correction numbers)"
    return status, basis, detail


def _uses_corrected(data: list[dict], refs: set[str], corrected: dict) -> bool:
    """Do the claim's data come from a file that holds the corrected figure or table (the same panel, when the
    correction names one)? Read from the file names: data/figure_1b_counts.csv is figure 1, panel b."""
    for x in data:
        if str(x.get("how", "")).startswith("conflict"):
            continue
        for f in _DATA_FILE.findall(x.get("cite", "")):
            stem = Path(f).stem.lower()
            for m in _FILE_REF.finditer(stem):
                # supplementary_table_02 is table s2; figure_1b is figure 1
                num = m.group(2).lstrip("s").lstrip("0") or "0"
                supp = m.group(2).startswith("s") or re.search(r"supp\w*[_\s.-]*$", stem[:m.start()])
                ref = f"{'table' if m.group(1).startswith('tab') else 'figure'} {'s' if supp else ''}{num}"
                panels = corrected.get(ref, set())
                if ref in refs and (not panels or "*" in panels or not m.group(3) or m.group(3) in panels):
                    return True
    return False


def _corrected_parts(d: dict) -> dict[str, set[str]]:
    """{"figure 1": {"a"}} from the published-correction problems of a dossier dict; "*" = no panel named."""
    out: dict[str, set[str]] = {}
    for p in (d.get("reporting_gaps") or {}).get("documented_problems", []):
        if not p.get("text", "").startswith("A published correction changes the paper"):
            continue
        for m in _CORR_REF.finditer(p["text"]):
            ref = _corr_ref_name(m)
            panel = (m.group(3) or m.group(4) or "*").lower()
            out.setdefault(ref, set()).add(panel)
    return out


def _states_reported(claim: str, reported: str) -> bool:
    """Does the claim itself carry the published figure that does not add up? A claim that only states the inputs
    ("0.50 ± 0.06") is not contradicted by a wrong Z written beside them in the same sentence: only the claim that
    states that Z is. With no published figure, or no claim text, every claim of the sentence counts."""
    nums = re.findall(r"\d+(?:\.\d+)?", reported or "")
    if not nums or not claim:
        return True
    for n in nums:
        forms = {n} | ({n[1:]} if n.startswith("0.") else set())  # "P = .014" writes 0.014
        if any(re.search(rf"(?<![\d.]){re.escape(f)}(?!\d)", claim) for f in forms):
            return True
    return False


def _stat_hits_of(d: dict) -> dict[int, list[dict]]:
    """claim n -> the statistics entries of a dossier dict (major, not adding up) redone from the very sentence
    that states the claim."""
    out: dict[int, list[dict]] = {}
    for e in (d.get("data_and_code_check") or {}).get("statistics", []):
        where = {m.group(1) for x in [e.get("cite", "")] + list(e.get("also_at") or []) for m in [_SID.search(x)] if m}
        if e.get("consistent", True) or e.get("severity") != "major" or not where:
            continue
        for c in d.get("claims") or []:
            sids = {k.group(1) for s in c.get("stated_at", []) for k in [_SID.search(s)] if k}
            if where & sids and _states_reported(c.get("claim", ""), e.get("reported", "")):
                out.setdefault(c["n"], []).append(e)
    return out


def _holds(c: dict, hits: list[dict]) -> bool:
    """A claim CONTRADICTED by its own statistics whose stated result still holds: the recomputation shows the
    paper understates its significance, the text check backs the claim, no data contradict it, and the claim is
    not a statement of no difference (there a more significant recomputation contradicts it)."""
    from .stats import NULL_FINDING

    return (bool(hits) and all("holds" in (h.get("direction") or h.get("what", "")) for h in hits)
            and c.get("verdict") in ("Supported", "Partially supported")
            and not any(str(x.get("how", "")).startswith("conflict") for x in c.get("data") or [])
            and not NULL_FINDING.search(c.get("claim", "")))


_INTERP = re.compile(r"\b(suggest\w*|indicat\w*|impl(?:y|ies|ied|ication)\w*|may|might|could|(?<!more )(?<!less )likely|probably|possibly|attribut\w*|"
                     r"explain\w*|owing to|due to|because|reflect\w*|role|mechanism|cannot fit|remains? the)\b", re.I)


def code_vs_methods_markdown(cm: dict | None) -> list[str]:
    if not cm or not (cm.get("differ") or cm.get("agree")):
        return []
    L = ["", "## Code against the methods", ""]
    for title, key in (("Where the code differs from what the paper says", "differ"),
                       ("Where the code does what the paper says", "agree")):
        L += [f"**{title}**", ""]
        L += [(f"- **{p['paper_says']} → {p['code_does']}.** " if p.get("paper_says") else "- ")
              + f"{p['what']} Paper: “{p['paper_quote']}” {p['paper_cite']} · code: `{p['code_quote']}` "
              f"{p['code_cite']}" for p in cm.get(key) or []] or ["- none found"]
        L.append("")
    L.append(f"Read by {cm.get('by', 'the model')} from {len(cm.get('files') or [])} code file(s); every point quotes the "
             "paper sentence and the code line it rests on, both found again in their files. A difference is a "
             "question for the authors, not a verdict on a claim.")
    return L


def why_not_assessed(c: dict, d: dict) -> str:
    """For a claim left CANNOT BE ASSESSED: what exactly is missing, in the paper's terms — the data it rests on and
    where they are, the script that could not reproduce it and why, the part of it no passage shows, or that it is
    the authors' interpretation. Never a vague "the tool could not"."""
    dc = d.get("data_and_code_check") or {}
    claim = c.get("claim", "")
    figs = list(_figures(claim))
    out: list[str] = []
    if is_in_part(c):
        # the part that is missing, in the check's own words (the first issue that names it)
        miss = next((str(i) for i in c.get("issues") or [] if not str(i).startswith(("Numbers not found",
                                                                                      "1 quote", "2 quote"))), "")
        if miss:
            out.append(f"Not shown: {miss.rstrip('.')}")
    tables = dc.get("tables_read") or []
    rec = next((r for r in dc.get("recomputations") or [] if r.get("claim") == c.get("n")), None)
    away = [x for x in dc.get("fetched") or [] if x.get("error") and not x.get("files")]
    notes = [p for p in (d.get("reporting_gaps") or {}).get("missing_information", [])
             if p.get("kind") == "availability"]
    failed = [e for e in dc.get("code") or [] if e.get("status") == "failed" and e.get("detail")]
    if figs and not tables:
        where = "; ".join(dict.fromkeys(f"{x.get('kind', '')} {x.get('key', '')}: {x['error']}".strip()
                                        for x in away)) or "; ".join(
            dict.fromkeys(re.sub(r"^Not in the supplied folder \(its README\):\s*", "", p.get("text", ""))[:160]
                          for p in notes[:2]))
        out.append("Its figures come from an analysis whose data are not in the folder"
                   + (f" ({where})" if where else ", and the paper names no public copy of them"))
    elif figs and tables:
        held_back = "; ".join(dict.fromkeys(
            re.sub(r"^Not in the supplied folder \(its README\):\s*(?:Not available:\s*)?", "", p.get("text", ""))[:150]
            for p in notes[:2]))
        if held_back:
            out.append(f"What it rests on is not among the supplied files: {held_back.rstrip('.')}")
        if rec and rec.get("status") == "not computable":
            out.append("The supplied data do not hold what it needs: " + str(rec.get("detail", ""))[:260].rstrip(" .")
                       + ("…" if len(str(rec.get("detail", ""))) > 260 else ""))
        elif not c.get("data"):
            out.append(f"None of the {len(tables)} supplied table(s) holds its figures, and no passage of the paper "
                       "other than its own sentence gives them")
    elif not figs:
        if c.get("type") in ("interpretation", "causal") or _INTERP.search(claim):
            out.append("It is the authors' interpretation: no result, table or data of the paper tests it directly")
        elif c.get("type") == "method":
            out.append("It describes what the method does; only running the method on the data would check it, and "
                       "no output of it in the paper or the folder shows this")
        elif not out:
            out.append("No result, table or data of the paper reports it apart from the sentence that states it")
    if failed and figs:
        f = failed[0]
        out.append(f"The authors' code could not reproduce it here: {Path(f['file']).name} {f['detail'].rstrip('.')}")
    return ". ".join(dict.fromkeys(x for x in out if x)) + ("." if out else "")


def refresh_status(d: dict) -> None:
    """Recompute, in place, every claim's status / basis / status_detail of a dossier dict, the status counts and
    the recommendation (call it after anything that changes a verdict, e.g. the citation check). The markdown is
    written from the dict, so nothing else needs updating. A dossier marked not reviewable stays so."""
    claims = d.get("claims") or []
    hits = _stat_hits_of(d)
    backing = _stat_backing_of(d)
    corrected = _corrected_parts(d)
    peers = peer_context(claims)
    for c in claims:
        c["status"], c["basis"], c["status_detail"] = _status(c, hits.get(c["n"]), corrected, backing.get(c["n"]),
                                                              peers)
        if c["status"] == "VERIFIED" and _status_kind(c, peers) == "figures in one row" and not hits.get(c["n"]):
            # the text check backed part of the claim, the data back every figure of it: say the latter only
            why = " ".join(s for s in re.split(r"(?<=\.)\s+", c.get("rationale", "")) if s and s not in _PARTIAL_WHY)
            note = (f"Every figure of the claim is in one row of the data ({_one_row_figures(c)})"
                    + (", the paper's own transcription of its table (not an independent reproduction)."
                       if all(x.get("transcription") for x in _data_backing(c)) else "."))
            if note not in why:
                c["rationale"] = (why + " " + note).strip()
    _overstated_is_not_verified(claims, d)
    _share_same_statement(claims)
    _link_related_claims(claims)
    for c in claims:
        _tidy_rationale(c, peers)
        c["why_not_assessed"] = why_not_assessed(c, d) if c.get("status") == "CANNOT BE ASSESSED" else ""
    for e in (d.get("data_and_code_check") or {}).get("statistics", []):
        e["claims"] = [c["n"] for c in claims if any(h is e for h in hits.get(c["n"], []))]
        e["backs_claims"] = [c["n"] for c in claims if str(c.get("basis", "")).startswith("statistics recomputed")
                             and c.get("status") != "CONTRADICTED" and any(h is e for h in backing.get(c["n"], []))]
    d["key_findings"] = _key_findings(claims, (d.get("reporting_gaps") or {}).get("documented_problems", []))
    sc = {s: sum(1 for c in claims if c.get("status") == s) for s in STATUSES}
    d["status_counts"] = sc
    if isinstance(d.get("stats"), dict):
        d["stats"]["statuses"] = dict(sc)
        d["stats"]["verdicts"] = {v: sum(1 for c in claims if c.get("verdict") == v) for v in VERDICTS}
    rec = d.get("recommendation") or {}
    if claims and rec.get("decision") != NOT_REVIEWABLE:
        decision, conf, reason = _recommend(d, hits, peers)
        d["recommendation"] = {"decision": decision, "confidence": conf, "reason": reason}
    if d.get("retracted") and (d.get("recommendation") or {}).get("decision") != NOT_REVIEWABLE:
        d["recommendation"] = {"decision": "Reject", "confidence": "high",
                               "reason": "The paper is marked as retracted: its findings should not be relied on, "
                                         "whatever the checks of its claims say."}


# the judge's own words that the claim says more than its evidence ("'highly significant' overstates a modest P")
_OVERSTATED_CLAIM = re.compile(r"(?<!not )(?<!n't )(?<!never )\b(?:overstat\w*|exaggerat\w*|too strong|"
                               r"goes beyond (?:what|the evidence))", re.I)
_SIGNIFICANCE = re.compile(r"significan|\bP\s*(?:value|[=<>])|\bZ\b", re.I)


def _overstated_is_not_verified(claims: list[dict], d: dict) -> None:
    """A claim the judge called supported while saying, in the same breath, that its wording overstates the evidence
    is verified only in part. When the recomputed statistics show the paper UNDERSTATES its significance, a remark
    that it overstates its significance is unfounded: it is dropped from the rationale and changes nothing."""
    understated = any(not e.get("consistent", True) and "understates" in str(e.get("direction", "")) + str(e.get("what", ""))
                      for e in (d.get("data_and_code_check") or {}).get("statistics", []))
    for c in claims:
        sents = [s for s in re.split(r"(?<=[.;])\s+", c.get("rationale", "")) if s]
        if understated:
            kept = [s for s in sents if not (_OVERSTATED_CLAIM.search(s) and _SIGNIFICANCE.search(s))]
            if len(kept) < len(sents):
                c["rationale"] = " ".join(kept)
                sents = kept
        if c.get("status") != "VERIFIED":
            continue
        said = [s for s in sents + list(c.get("issues") or []) if _OVERSTATED_CLAIM.search(s)
                and not (understated and _SIGNIFICANCE.search(s))]
        if said:
            c["status"] = "CANNOT BE ASSESSED"
            c["status_detail"] = f"{IN_PART_NOTE}: its wording goes further than its evidence ({said[0].strip().rstrip('.')})"


_RANK = {"VERIFIED": 3, "VERIFIED (in part)": 2, "CANNOT BE ASSESSED": 1}


def _share_same_statement(claims: list[dict]) -> None:
    """Two claims of one paper that state the same thing (the abstract's sentence and its results sentence, or one
    with a clause added) share one status and basis: the better of the two. Not when either is CONTRADICTED."""
    for i, a in enumerate(claims):
        for b in claims[i + 1:]:
            if not _restates(a.get("claim", ""), b.get("claim", "")):
                continue
            if "CONTRADICTED" in (a.get("status"), b.get("status")):
                continue
            ra, rb = _RANK.get(a.get("status"), 0), _RANK.get(b.get("status"), 0)
            plain = ("text only", "no evidence found", "figure only")
            pa, pb = a.get("basis") in plain, b.get("basis") in plain
            if ra != rb:
                best, other = (a, b) if ra > rb else (b, a)
            elif pa != pb:  # same status: the basis that checked something beats "text only"
                best, other = (b, a) if pa else (a, b)
            else:  # the same status on bases of the same kind: each keeps its own
                best = other = None
            if best is not None:
                for k in ("status", "basis", "status_detail"):
                    other[k] = best[k]
                # the evidence that verified the one shows the other too: the reader sees it on both
                have = {e.get("cite") for e in other.get("evidence") or []}
                for e in best.get("evidence") or []:
                    if e.get("found_by") and e.get("cite") not in have:
                        other.setdefault("evidence", []).append(dict(e))
            for x, y in ((a, b), (b, a)):
                note = f"Claims {min(a['n'], b['n'])} and {max(a['n'], b['n'])} state the same result; they share one status."
                if note not in (x.get("notes") or []):
                    x.setdefault("notes", []).append(note)


# what a claim says happens (binding, an increase, an association): another claim backs it only if it says the same
_RELATION = ("bind", "associat", "increas", "decreas", "reduc", "elevat", "express", "inhibit", "activat", "predict",
             "correlat", "detect", "improv", "enhanc", "suppress", "induc", "block", "interact", "regulat",
             "upregulat", "downregulat", "caus", "protect", "differ", "requir", "accumulat", "deplet", "enrich")
_NEGATED = re.compile(r"\b(?:not|no|never|neither|nor|without|fail(?:ed|s)? to)\b", re.I)


def _rel_terms(text: str) -> tuple[set[str], set[str]]:
    """(key terms, acronyms as written) of a text, OCR variants of βA4 made one."""
    t = _norm_ocr(text)
    acr = {w.lower() for w in re.findall(r"\b[A-Za-z]*[A-Z][A-Za-z]*[A-Z][A-Za-z]*\b", t) if 2 <= len(w) <= 6}
    return _key_terms(t), acr


def _expands(acr: str, text: str) -> bool:
    """Is the acronym the initials-in-order of a phrase of the text ("csf": cerebrospinal fluid, "apoe":
    apolipoprotein E)? First letter starts the phrase, last letter starts its last word."""
    words = re.findall(r"[a-z]+", _norm_ocr(text).lower())
    for i, w in enumerate(words):
        if len(w) < 3 or w[0] != acr[0]:
            continue
        for j in range(i + 2, min(len(words), i + len(acr)) + 1):
            phrase = words[i:j]
            if phrase[-1][0] != acr[-1]:
                continue
            it = iter("".join(phrase))
            if all(ch in it for ch in acr):
                return True
    return False


def _shared_with(a: str, b: str) -> set[str]:
    """Key terms two claims share, an acronym of one counted with the phrase it stands for in the other."""
    ta, aa = _rel_terms(a)
    tb, ab = _rel_terms(b)
    shared = ta & tb
    shared |= {x for x in ab - ta if _expands(x, a)} | {x for x in aa - tb if _expands(x, b)}
    return shared


def _link_related_claims(claims: list[dict]) -> None:
    """A claim the tool could not assess, whose finding other claims of the same paper VERIFIED: name them
    ("supported by claims 11, 13"). They must share two key terms with it, one of them what the claim says happens
    (binding, an increase) when it says so, and must not deny it ("did not bind"); without such a word, three.
    The status stays CANNOT BE ASSESSED: nothing matching the claim itself was found."""
    for c in claims:
        c.pop("supported_by", None)
    verified = [c for c in claims if c.get("status") == "VERIFIED"]
    for c in claims:
        # a headline claim (abstract, conclusion) the tool could not assess, that does not itself deny something
        if c.get("status") != "CANNOT BE ASSESSED" or c.get("basis") == "cited prior work" \
                or _NEGATED.search(c.get("claim", "")) \
                or not any("abstract" in s or "conclusion" in s for s in c.get("stated_at") or []):
            continue
        rels = {r for r in _RELATION if any(t.startswith(r) for t in _rel_terms(c.get("claim", ""))[0])}
        figs = set(_figures(c.get("claim", "")))
        found = []
        for v in verified:
            if v is c or _NEGATED.search(v.get("claim", "")):
                continue
            if figs and not figs & set(_figures(v.get("claim", ""))):  # its figures are not in the other claim
                continue
            shared = _shared_with(c.get("claim", ""), v.get("claim", ""))
            if rels:
                ok = len(shared) >= 3 and any(t.startswith(r) for t in shared for r in rels)
            else:
                ok = len(shared) >= 4
            if ok:
                found.append(v["n"])
        if found:
            c["supported_by"] = found
            nums = ", ".join(map(str, found))
            c["basis"] = "related verified claims"
            c["status_detail"] = (f"no passage matching this claim was found by the tool; supported by claim"
                                  f"{'s' if len(found) > 1 else ''} {nums} (VERIFIED), which share its key terms")


def _tidy_rationale(c: dict, peers: dict | None = None) -> None:
    """The text check's words agree with the status: "Key terms ... reappear in the cited passages. The cited
    passages state the result" only when independent passages back it; "Only part of the claim is backed" never
    under a VERIFIED. Idempotent."""
    r = c.get("rationale", "") or ""
    if c.get("status") == "VERIFIED" and c.get("verdict") == "Partially supported":
        r = " ".join(s for s in re.split(r"(?<=\.)\s+", r) if s and s not in _PARTIAL_WHY)
    basis = str(c.get("basis", ""))
    other = str(c.get("status", "")).startswith("VERIFIED") and (
        basis.startswith(("statistics recomputed", "data", "related verified")) or bool(_data_backing(c)))
    if not (c.get("status") == "VERIFIED" and independent_evidence(c, peers)):
        r = r.replace("Key terms and figures of the claim reappear in the cited passages.", "").strip()
        r = r.replace("The cited passages state the result and", "The paper states this and")
        r = r.replace("The cited passages state the result.",
                      f"The paper states this; the check rests on the {basis or 'data'} below." if other else
                      "The paper states this; the tool found nothing independent to check it against.")
    r = re.sub(r"\s{2,}", " ", r).strip()
    if not r:  # never an empty text check
        r = (f"Checked against the {basis} below." if basis and basis != "text only"
             else "The cited passages state the result.")
    c["rationale"] = r


def _title_claims(d: dict) -> list[dict]:
    """The claims that state the title's finding(s): for each part of the title ("X binds Y and Z is more
    frequent"), the headline claim(s) sharing most key terms with it, three at least."""
    claims = d.get("claims") or []
    parts = [p for p in re.split(r"\s+and\s+|;", _norm_ocr(d.get("title", "")).replace("-", " ")) if p.strip()]
    out = []
    for p in parts:
        tp = _key_terms(p)
        scored = [(len(tp & _key_terms(c.get("claim", "").replace("-", " "))), c) for c in claims
                  if any(("abstract" in s or "conclusion" in s) for s in c.get("stated_at") or [])]
        best = max((s for s, _ in scored), default=0)
        if best >= 3:
            out += [c for s, c in scored if s == best and c not in out]
    return out


def _recommend(d: dict, hits: dict[int, list[dict]], peers: dict | None = None) -> tuple[str, str, str]:
    """(decision, confidence, reason) from a dossier dict whose claims carry their status."""
    claims = d.get("claims") or []
    gaps = d.get("reporting_gaps") or {}
    problems, mconc = gaps.get("documented_problems", []), gaps.get("methods_concerns", [])
    stats = (d.get("data_and_code_check") or {}).get("statistics", [])
    sc = d["status_counts"]
    n = max(1, len(claims))
    n_prob = len(problems)
    # a claim contradicted by its own statistics counts as contradicted, unless the recomputation shows the
    # paper understates a result that still holds (see _holds): then it is a documented problem to correct
    by_stats = [c for c in claims if c.get("status") == "CONTRADICTED" and c["n"] in hits]
    holds = [c for c in by_stats if _holds(c, hits[c["n"]])]
    n_contra = sc["CONTRADICTED"] - len(holds)
    n_part = sum(1 for c in claims if c.get("status") == "CANNOT BE ASSESSED" and is_in_part(c))
    n_cannot = sc["CANNOT BE ASSESSED"] - n_part
    if n_contra >= 2 or any("inconsistency" in p["text"] for p in problems) and n_contra:
        rec = "Major revision"
    elif n_contra == 1 or n_part / n > 0.5:
        # claims the tool could not check are a limit of the check, not a fault of the paper: they lower the
        # confidence, never raise the decision
        rec = "Major revision"
    elif any(m.get("severity") == "major" for m in mconc) and n_part + n_cannot:
        rec = "Major revision"
    elif n_prob or mconc or n_part or n_cannot or holds:
        rec = "Minor revision"
    else:
        rec = "Accept"
    # confidence = how much of the verdict rests on pointed-at evidence (a quote or a data cell), not on who judged
    # (the claim's own sentence repeats the claim: it is not evidence, so it does not count as traced)
    traced = sum(1 for c in claims if c.get("data") or independent_evidence(c, peers)
                 or str(c.get("basis", "")).startswith("statistics recomputed")) / n
    assessed = (n - sum(1 for c in claims if c.get("verdict") == "Cannot be assessed")) / n
    conf = "high" if traced >= 0.8 and assessed >= 0.8 else ("medium" if traced >= 0.5 and assessed >= 0.5 else "low")
    if conf == "high" and any(c.get("status") == "CANNOT BE ASSESSED" for c in _title_claims(d)):
        conf = "medium"  # the paper's title finding itself could not be assessed: never high confidence
    key = d.get("key_findings") or []
    # does a statistic that does not add up change the conclusion? that comes first. "The stated difference holds"
    # is said only of a statistic whose claim does hold
    held = [e for c in holds for e in hits[c["n"]]]
    tied = [e for c in claims for e in hits.get(c["n"], [])]
    directions = []
    for e in stats:
        dr = e.get("direction") or ""
        if e.get("consistent", True) or not dr:
            continue
        if "holds" in dr and any(e is t for t in tied) and not any(e is h for h in held):
            dr = dr.split("; the stated difference holds")[0]
        directions.append(dr)
    directions = list(dict.fromkeys(directions))
    lead = " ".join(d_[0].upper() + d_[1:] + "." for d_ in directions)
    if holds and n_contra == 0:
        lead += (f" {'Claims' if len(holds) > 1 else 'Claim'} {', '.join(str(c['n']) for c in holds)} "
                 f"{'are' if len(holds) > 1 else 'is'} CONTRADICTED by the paper's own statistics, "
                 "a reporting error to correct that does not overturn the stated result.")
    if key and not any(d_ in key[0]["text"] for d_ in directions):
        lead = (lead + " " if lead else "") + key[0]["text"]
    reason = ((lead.strip() + " ") if lead.strip() else "") + (
        f"{sc['VERIFIED']} of {len(claims)} main claims VERIFIED, {sc['CONTRADICTED']} CONTRADICTED"
        + (f" ({len(by_stats)} by the paper's own statistics)" if by_stats else "")
        + f", {sc['CANNOT BE ASSESSED']} CANNOT BE ASSESSED"
        + (f" ({n_part} of them verified in part)" if n_part else "") + f"; {n_prob} documented problem(s).")
    if n_cannot / n > 0.5:
        reason += (f" Most claims ({n_cannot} of {len(claims)}) could not be checked by the tool: a limit of the "
                   "check, not a fault found in the paper.")
    # the expert assessment: conclusions that do not follow, or follow only in part with several major concerns,
    # are a major revision at least (never a reason to reject on its own: rejection rests on the checks)
    ex = d.get("expert") or {}
    follows = (ex.get("conclusion") or {}).get("follows", "")
    majors = len(ex.get("major") or [])
    if rec in ("Accept", "Minor revision") and (follows == "no" or (follows == "partly" and majors >= 2)):
        rec = "Major revision"
        reason += (f" The expert assessment finds that the conclusions follow "
                   f"{'only in part' if follows == 'partly' else 'not'} from the evidence ({majors} major concern"
                   f"{'s' if majors != 1 else ''}).")
    return rec, conf, reason


def _map_verdict(a: ClaimAudit, data_hits: list, data_present: bool) -> tuple[str, str]:
    v = a.verdict
    if v == Verdict.CONTRADICTED:
        return "Not supported", "The paper's own evidence contradicts the claim."
    if v == Verdict.SUPPORTED:
        if any(i.startswith(("Causal wording", "Absolute wording")) for i in a.issues):
            return "Partially supported", "The evidence backs the finding but not the strength of its wording."
        return "Supported", "The cited passages state the result" + (" and the data reproduce its numbers." if data_hits
                                                                    else ".")
    if v == Verdict.PARTIAL:
        return "Partially supported", "Only part of the claim is backed by the cited evidence."
    if v == Verdict.EXTERNAL:
        return "Cannot be assessed", "The claim rests on cited prior work that is not in this collection."
    # unsupported: no backing passage found in the paper
    if data_hits:
        return "Partially supported", "No passage matching this claim was found by the tool, but its numbers are found in the data."
    # what the tool found, never a statement that the paper has no evidence
    return "Cannot be assessed", ("No passage matching this claim was found by the tool in the paper or its data."
                                  if data_present else
                                  "No passage matching this claim was found by the tool in the paper; no data were provided.")


_CORRECTS = re.compile(r"\b(should (?:read|have|be)|incorrect|corrected|instead of|erroneous|in error|were wrong|"
                       r"inadvertently|reversed|swapped|transposed|mislabell?ed)\b", re.I)
# the value a correction puts in place: "should read 4.6×10−5", "should have been 'U01MH119509' instead of ..."
_CORR_VALUE = re.compile(r"should (?:read|have been|be)\s+[‘'\"“]?([^\s,;‘’'\"“”]+)", re.I)
_RELABEL = re.compile(r"\blabels?\b.{0,200}?\b(?:reversed|swapped|transposed|interchanged)\b|"
                      r"\b(?:reversed|swapped|transposed|interchanged)\b.{0,80}?\blabels?\b", re.I)
# "the column labels 'early.pathology.mean' and 'late.pathology.mean' were inadvertently reversed": the labels
_SWAPPED_LABELS = re.compile(r"\blabels?\s+(.{0,200}?)\s+(?:were|was|are|have been)\s+(?:\w+\s+)?"
                             r"(?:reversed|swapped|transposed|interchanged)\b", re.I)
_COSMETIC = re.compile(r"\b(?:symbol|footnote marker|asterisk|dagger)\b.{0,80}\b(?:deleted|removed|omitted)\b", re.I)


def _norm_value(v: str) -> str:
    return re.sub(r"\s+", "", v.replace("−", "-").replace("–", "-")).rstrip(".").lower()


def _already_in_paper(part: str, doc: Document) -> str:
    """The corrected value of one correction sentence that the supplied paper already shows ("" when none): the
    value, in a sentence that also names the same row (an identifier such as rs864745) when the correction names one."""
    vals = [v.rstrip(".") for v in _CORR_VALUE.findall(part) if re.search(r"\d", v)]
    ids = [i.lower() for i in re.findall(r"\b[A-Za-z]{1,4}\d{3,}\b", part)]
    for v in vals:
        for x in doc.sentences:
            t = _norm_value(x.text)
            if _norm_value(v) in t and (not ids or any(i in t for i in ids)):
                return v + (f" for {ids[0]}" if ids else "")
    return ""


def supplement_evidence(claim: str, supp_docs: dict[str, Document]) -> list[tuple[str, "Sentence"]]:
    """Sentences of the supplementary PDFs that state the claim's key figure with its key terms."""
    from .retrieve import numbers, tokens

    key = {n for v, dec, pct, shown in claim_numbers(claim) if dec >= 1 or pct or v >= 10 for n in numbers(shown)}
    if not key or not supp_docs:
        return []
    ct = set(tokens(claim))
    out = []
    for f, d in supp_docs.items():
        for s in d.sentences:
            if s.kind not in (Kind.TEXT, Kind.TABLE, Kind.CAPTION):
                continue
            if numbers(s.text) & key and len(ct & set(tokens(s.text))) >= 3:
                out.append((f, s))
    return out


def _orphan_numbers(a: ClaimAudit, doc: Document, bundle: DataBundle, hits: list,
                    supp_docs: dict[str, Document] | None = None) -> list[str]:
    """Decimal or percentage figures of the claim that occur nowhere in the paper except in the sentence that
    states the claim, and not in the data either. A reported result whose figure exists nowhere else has no
    evidence behind it (typical of an invented finding)."""
    from .retrieve import numbers

    own = set(a.claim.source_ids)
    secs = {doc.get(i).section for i in own if doc.get(i)}
    if not secs or secs - {"abstract", "conclusion", "introduction", "front matter"}:
        return []  # stated in the results: that sentence is itself the primary report
    elsewhere = set()
    for s in doc.sentences:
        if s.id not in own:
            elsewhere |= numbers(s.text)
    for d in (supp_docs or {}).values():
        for s in d.sentences:
            elsewhere |= numbers(s.text)
    found = {shown for shown, _ in hits}
    out = []
    for v, dec, pct, shown in claim_numbers(a.claim.text):
        if (dec >= 1 or (pct and v >= 10)) and shown not in found:
            n = numbers(shown)
            if n and not (n & elsewhere) and not any(abs(f.value - v) < 0.5 * 10 ** -dec + 1e-9 for f in bundle.facts):
                out.append(shown)
    return out


_NOT_FOUND = "Numbers not found in the cited evidence: "


def _same_row_numbers(claim: str, hits: list, clash: list, bundle: DataBundle) -> list[tuple[str, object]]:
    """Numbers of the claim that no data fact matched by itself but that a cell of the very row backing its other
    numbers holds (the claim's 0.900 and 0.901 are in a row whose P column holds the claim's P = 0.49)."""
    from .data import matches

    rows = {f.row for _, f in hits if getattr(f, "row", "")}
    taken = {shown for shown, _ in hits} | {shown for shown, _ in clash}
    out = []
    if not rows:
        return out
    for v, dec, pct, shown in claim_numbers(claim):
        if shown in taken or pct or (dec == 0 and abs(v) < 10):  # "2 groups" is too common to trace
            continue
        f = next((f for f in bundle.facts if f.how == "cell" and f.row in rows and matches(v, dec, pct, f)), None)
        if f is not None:
            out.append((shown, f))
            taken.add(shown)
    return out


def _num_of(text: str) -> set[str]:
    from .retrieve import numbers

    return numbers(text)


def _shown_issues(c: dict) -> list[str]:
    """The claim's issues as the dossier shows them: a "not found" number that another sentence of the paper holds
    is left out of "Numbers not found in the cited evidence" (the issue is dropped when nothing is left); an issue
    said twice is shown once."""
    return list(dict.fromkeys(_drop_found_numbers(list(c.get("issues") or []), list(c.get("found_elsewhere") or []))))


def _drop_found_numbers(issues: list[str], found: list[str]) -> list[str]:
    """A number of the claim that a data file holds is not "not found": drop it from the text check's
    "Numbers not found in the cited evidence" issue (the issue goes when nothing is left), so the dossier never
    says both "0.11 matches the data" and "0.11 not found"."""
    from .retrieve import numbers

    have = set().union(*(numbers(f) for f in found)) if found else set()
    out = []
    for i in issues:
        if i.startswith(_NOT_FOUND) and have:
            left = [x for x in i[len(_NOT_FOUND):].split(", ") if not (numbers(x) and numbers(x) <= have)]
            if not left:
                continue
            i = _NOT_FOUND + ", ".join(left)
        out.append(i)
    return out


# ----------------------------------------------------------------- fetched resources

def _fetched_summary(folder: Path) -> list[dict]:
    """The public resources the paper cites that were fetched for this review (fetched/summary.json)."""
    p = Path(folder) / "fetched" / "summary.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    except Exception:
        return []


# ----------------------------------------------------------------- code

def check_code(folder: Path, bundle: DataBundle, run: bool, timeout: int = 120) -> list[dict]:
    """List the code files; run Python scripts in a scratch copy when asked (timeout, no network calls made
    by us). Each entry says what was verified, what failed and what could not be run."""
    from .runcode import load_manifest

    ran = load_manifest(folder)  # the scripts run before the review (runcode.run_folder), with what they printed
    out = []
    for rel in bundle.code_files:
        p = folder / rel
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        entry = {"file": rel, "lines": len(lines), "status": "not run", "detail": ""}
        if rel in ran:
            r = ran[rel]
            entry["status"] = {"ran": "ran", "failed": "failed", "timed out": "failed"}.get(r.get("status"), "not run")
            entry["detail"] = r.get("detail", "") + (f"; its output is kept in {r['output']} and read as evidence"
                                                     if r.get("output") else "")
            if r.get("output"):
                entry["output"] = r["output"]
        elif rel.startswith("fetched/"):  # downloaded, not supplied: read, never executed
            entry["detail"] = "fetched from the repository the paper cites: read, not run"
        elif p.suffix.lower() == ".py" and run:
            import shutil
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                dst = Path(tmp) / "work"
                shutil.copytree(folder, dst)
                t0 = time.time()
                try:
                    r = subprocess.run([sys.executable, "-I", str(dst / rel)], cwd=str((dst / rel).parent),
                                       capture_output=True, text=True, timeout=timeout)
                    ok = r.returncode == 0
                    entry["status"] = "ran" if ok else "failed"
                    tail = (r.stdout if ok else r.stderr).strip().splitlines()[-6:]
                    entry["detail"] = f"exit {r.returncode} in {time.time() - t0:.0f}s; " + " / ".join(tail)[:400]
                    entry["stdout"] = r.stdout[-4000:]
                except subprocess.TimeoutExpired:
                    entry["status"] = "failed"
                    entry["detail"] = f"did not finish within {timeout}s"
        elif p.suffix.lower() in (".r", ".rmd"):
            entry["detail"] = "R script: R is not part of this system's runtime, so it was read but not run"
        elif p.suffix.lower() == ".ipynb":
            n = sum(1 for t in bundle.tables if t.file == rel)
            entry["detail"] = (f"notebook: the outputs stored in it were read ({n} cell output(s) with numbers, each "
                               "number citable to its cell and line); not re-executed" if n else
                               "notebook: no printed numbers stored in it; not re-executed")
        if rel.startswith("fetched/") and p.suffix.lower() == ".ipynb":
            n = sum(1 for t in bundle.tables if t.file == rel)
            if n:
                entry["detail"] += f"; its stored outputs were read ({n} cell output(s) with numbers)"
        out.append(entry)
    return out


# ----------------------------------------------------------------- README notes on availability

_AVAIL = re.compile(r"\b(not (?:available|included|provided|deposited|public)|available (?:through|from|on request|upon)|"
                    r"access terms|controlled access|restricted|linked here|returned a verification page|"
                    r"could not be|not part of|participant-level|raw data|only (?:the )?summary)\b", re.I)


def availability_notes(folder: Path, docs: list[str]) -> list[dict]:
    out = []
    for rel in docs:
        if not rel.lower().endswith(".md"):
            continue
        try:
            text = (folder / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            if _AVAIL.search(line):
                clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line).strip(" -*")
                out.append({"note": clean[:300], "cite": f"{rel}, line {ln}"})
    return out


# ----------------------------------------------------------------- summary

SUMMARY_SYSTEM = """You summarise what a scientific paper claims, for a peer-review dossier.
Use only the text given. At most 120 words, plain prose, no lists, no evaluation, no information that is not in the text.
Answer with JSON only: {"summary": "..."}"""


def make_summary(doc: Document, llm: LLM | None) -> str:
    abstract = [s.text for s in doc.sentences if s.section == "abstract" and s.kind == Kind.TEXT]
    if not abstract:
        abstract = [s.text for s in doc.sentences if s.kind == Kind.TEXT and s.section in ("introduction", "body")][:8]
    from .claims import _THANKS

    abstract = [s for s in abstract if not _THANKS.search(s) and len(s.split()) <= 80]
    if llm and abstract:
        try:
            r = llm.complete_json(SUMMARY_SYSTEM, f"Title: {doc.title}\n\n" + " ".join(abstract)[:6000], max_tokens=600)
            s = str(r.get("summary", "")).strip() if isinstance(r, dict) else str(r).strip()
            if len(s.split()) > 150:  # keep whole sentences within the limit
                s = _fit(re.split(r"(?<=[.!?])\s+", s), 150)
            if len(s.split()) >= 20:
                return s
        except Exception as e:  # fall back to the extractive summary
            warn(f"summary: {e}")
    out = _fit(abstract, 150)  # extractive: the authors' own words, at most 150
    return out or "(no abstract could be read from this paper)"


def _fit(sentences: list[str], limit: int) -> str:
    out, words = [], 0
    for s in sentences:
        n = len(s.split())
        if words + n <= limit:
            out.append(s)
            words += n
    return " ".join(out)


# ----------------------------------------------------------------- the dossier

# words of a file name that mark a companion file, never the paper itself; whole words only, so that
# "Vitamin_D_Supplementation_Trial" or "Reporting_of_adverse_events" stay papers
_COMPANION_WORDS = {"supp", "suppl", "supplement", "supplements", "supplementary", "supplemental", "appendix",
                    "appendices", "correction", "corrections", "corrigendum", "erratum", "errata", "esm", "moesm"}


def _is_companion(stem: str) -> bool:
    words = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", stem)  # Smith_SI_appendix, SupplementaryInfo, supp1
    low = [w.lower() for w in words]
    return (any(w in _COMPANION_WORDS for w in low) or any(w in ("SI", "si") for w in words)
            or any(a == "reporting" and b == "summary" for a, b in zip(low, low[1:])))


def find_paper(folder: Path) -> Path | None:
    for name in ("paper.pdf", "main.pdf", "article.pdf"):
        if (folder / name).exists():
            return folder / name
    pdfs = [p for p in folder.glob("*.pdf")]
    main = [p for p in pdfs if not _is_companion(p.stem)]
    pdfs = main or pdfs  # if every name looks like a companion file, fall back to the largest of them
    if pdfs:
        return max(pdfs, key=lambda p: p.stat().st_size)
    for ext in ("*.md", "*.txt"):
        c = sorted(p for p in folder.glob(ext) if p.name.lower() != "readme.md")
        # an article before the notes, licence or to-do list beside it
        c.sort(key=lambda p: p.stem.lower().startswith(_NOT_ARTICLE_TEXT))
        if c:
            return c[0]
    return None


_NOT_ARTICLE_TEXT = ("readme", "notes", "note", "todo", "license", "licence", "changelog", "citation", "contributing",
                     "requirements", "manifest", "sources")


def review_paper(folder: str | Path, llm: LLM | str | None = "auto", max_claims: int = 15, workers: int = 4,
                 run_code: bool = True, max_recompute: int = 15, doc: Document | None = None,
                 sources: dict | None = None) -> dict:
    """doc: an already-loaded (e.g. modified) paper to review in place of the folder's PDF.
    sources: the collection manifest (sources.csv) keyed by "<paper folder>/<file>", when there is one."""
    folder = Path(folder)
    pid = folder.name
    t0 = time.time()
    if isinstance(llm, str):
        llm = make_llm(llm, None)
    paper = find_paper(folder)
    if paper is None:
        return _empty(pid, "no paper file (PDF, Markdown or text) was found in this folder")
    doc = doc or load(paper)
    paper_rel = paper.relative_to(folder).as_posix()
    supp_docs: dict[str, Document] = {}
    for p in sorted(folder.rglob("*.pdf")):
        if p != paper:
            try:
                supp_docs[p.relative_to(folder).as_posix()] = load(p)
            except Exception as e:
                warn(f"{p.name}: {e}")
    bundle = load_data(folder, skip={paper_rel})
    sources = sources or {}
    transcribed = transcribed_files(pid, {t.file for t in bundle.tables}, sources)

    def from_transcription(where: str) -> bool:
        return any(where.startswith(rel) for rel in transcribed)

    rep = audit(doc, llm=llm, max_claims=max_claims, workers=workers)

    checks: list[ClaimCheck] = []
    budget = max_recompute
    sent_nums = {s.id: _num_of(s.text) for s in doc.sentences}
    for n, a in enumerate(rep.audits, 1):
        stated = [cite_sentence(pid, doc, sid, paper_rel) for sid in a.claim.source_ids][:2]
        hits = find_support(a.claim.text, bundle)
        rc = None
        if llm and bundle.tables and not hits and budget > 0 and claim_numbers(a.claim.text):
            rc = recompute(a.claim.text, bundle, llm)  # redo the analysis from the data
            if rc and rc["status"] != "not computable":
                budget -= 1
        verdict, why = _map_verdict(a, hits or ([1] if rc and rc["status"] == "reproduced" else []),
                                    bool(bundle.tables))
        if hits and all(from_transcription(f.where) for _, f in hits) and not (rc and rc["status"] == "reproduced"):
            # the data file is the paper's own table typed out again: agreement is not an independent reproduction
            why = why.replace(" and the data reproduce its numbers.",
                              " and its numbers match the paper's own transcription of its table "
                              "(not an independent reproduction).")
            why = why.replace("but its numbers are found in the data.",
                              "but its numbers are found in the paper's own transcription of its table.")
        supp = supplement_evidence(a.claim.text, supp_docs)
        if supp and verdict == "Cannot be assessed":
            verdict = "Partially supported"
            why = "The main text does not back it, but a supplement reports the same result (see the supplement quotes)."
        orphan = _orphan_numbers(a, doc, bundle, hits, supp_docs)
        if orphan and verdict in ("Supported", "Partially supported") and not (rc and rc["status"] == "reproduced"):
            verdict = "Cannot be assessed"
            why = (f"Its key figure(s) {', '.join(orphan)} appear nowhere else in the paper, its supplements or its data, "
                   "so the result cannot be traced to any evidence.")
        # the data check runs on what the PAPER says: the sentence(s) that state the claim, not a model's rewording
        # of them (a merged sentence can pair a figure with the wrong data row); a claim with no sentence of its
        # own is checked as written
        own = [s_.text for sid in a.claim.source_ids for s_ in [doc.get(sid) if hasattr(doc, "get") else None] if s_]
        clash, swaps = [], []
        for t in own or [a.claim.text]:
            clash = clash or find_conflicts(t, bundle)
            swaps = swaps or find_swaps(t, bundle)
        for x, fx, y, fy in swaps:  # each figure belongs to the other group: cite where each really is
            clash += [(x, fy), (y, fx)]
        # a figure of the claim that no other sentence of the paper gives: a changed number looks exactly like that
        elsewhere_nums = set().union(*(v for k, v in sent_nums.items() if k not in a.claim.source_ids))
        not_anywhere = any(i.startswith(_NOT_FOUND) for i in a.issues) or bool(
            {n for n in _num_of(a.claim.text) if not (float(n) < 0.06 and "." in n)} - elsewhere_nums)
        if (verdict == "Not supported" and not clash and not not_anywhere
                and any(_RECONCILED.search(i) for i in a.issues + [a.rationale or ""])):
            # the check itself names a reading under which both figures are right: not a contradiction
            verdict = "Partially supported"
            why = "The figures differ, but the check names a reading under which both are right; it is not settled."
        if verdict == "Not supported" and not clash and any(_MISREAD.search(i) for i in a.issues + [a.rationale or ""]):
            # the check itself says the claim, as extracted, misreads the paper's own sentence: the fault is in the
            # extraction, not in the paper, and the paper is never accused for it
            verdict = "Partially supported"
            why = ("The claim as extracted words the paper's sentence differently from what it says; the paper itself is "
                   "not contradicted.")
        if (verdict == "Not supported" and not clash and any(_rounding_only(i) for i in a.issues)
                and all(_rounding_only(i) or not re.search(r"\d", i) for i in a.issues)):
            # the only "different value" is rounding ("at most 4%" for 4.1%): not a contradiction
            verdict = "Partially supported"
            why = "The only difference the check found is rounding; the paper's figure rounds to the claim's."
        if clash:
            verdict = "Not supported"
            why = ("The claim gives each group the other group's figure: " if swaps else
                   "The paper's own data contradict a number of the claim: ") + "; ".join(
                f"the claim says {shown}, {f.where} holds {f.shown}" for shown, f in clash) + "."
        ev = []
        for e in a.evidence[:4]:
            ev.append({"quote": e.quote, "cite": cite_sentence(pid, doc, e.sentence_id, paper_rel), "role": e.role})
        for f, s in supp[:2]:
            ev.append({"quote": s.text, "cite": cite_sentence(pid, supp_docs[f], s.id, f), "role": "supports (supplement)"})
        for e in ev:  # a passage that holds the data's value, not the claim's, speaks against the claim
            if any(re.search(rf"(?<![\d.]){re.escape(f.shown)}(?![\d])", e["quote"]) and
                   not re.search(rf"(?<![\d.]){re.escape(shown)}(?![\d])", e["quote"]) for shown, f in clash):
                e["role"] = "contradicts"
        # shown only (the verdict above is already set): other numbers of the claim in the very data row that backs it
        shown_hits = (hits + _same_row_numbers(a.claim.text, hits, clash, bundle))[:6]
        data = [{"number": shown, "cite": cite_data(pid, f.where), "how": f.how} for shown, f in shown_hits]
        data += [{"number": shown, "cite": cite_data(pid, f.where), "how": f"conflict: data hold {f.shown}"}
                 for shown, f in clash]
        for x, (_, f) in zip(data, shown_hits + clash):
            if from_transcription(f.where):
                x["transcription"] = True
        issues = _drop_found_numbers(list(a.issues), [shown for shown, _ in shown_hits])
        # shown, not judged: a "not found" number that another sentence of the paper holds is not presented as
        # missing (the issue itself stays as the text check wrote it)
        elsewhere = [x for i in issues if i.startswith(_NOT_FOUND) for x in i[len(_NOT_FOUND):].split(", ")
                     if _num_of(x) and _num_of(x) <= set().union(*(v for k, v in sent_nums.items()
                                                                  if k not in a.claim.source_ids))]
        for shown, f in clash:
            issues.append(f"Data conflict: the claim says {shown}; {f.where} holds {f.shown}.")
        if rc and rc["status"] == "reproduced":
            data.append({"number": rc["reported"], "how": "recomputed",
                         "cite": cite_data(pid, f"{rc['table']}: {rc['quantity']} = {rc['value']:.4g} (recomputed)")})
        # a model-written recomputation that "differs" is not evidence against the paper: it is listed, in neutral
        # terms, only in the data section (Recomputation inconclusive), never as an issue or a question
        own = a.rationale.strip() if a.rationale else ""
        if own.startswith("No passage") and why.startswith("No passage"):
            own = ""  # "No passage in the paper backs this claim." said once, not twice
        # what the tool found, not a statement about the paper
        own = own.replace("No passage in the paper backs this claim.", "No passage matching this claim was found by the tool.")
        rationale = (own + " " if own else "") + why
        checks.append(ClaimCheck(n, a.claim.text, a.claim.type.value, stated, verdict, rationale.strip(), ev, data,
                                 issues, a.verdict.value, rc, found_elsewhere=elsewhere))

    # statistics redone without a model: from the paper's own text and from the data tables
    from .stats import data_checks, text_checks

    stats = []
    for name, run in (("text", lambda: text_checks(doc, pid, paper_rel)), ("data", lambda: data_checks(bundle, pid))):
        try:  # a failed recomputation must not cost the dossier, nor the other kind of statistics
            stats += run()
        except Exception as e:
            warn(f"statistics ({name}): {e}")
    related = _related_persons(doc)
    for st in stats:  # counts redone as independent observations, in a sample of related persons: a rough check
        if st.kind in ("trend", "chi2-2x2", "two-means") and related and related not in st.rough:
            st.rough = f"{st.rough}; {related}" if st.rough else related  # alleles of related persons: both
    stat_entries = _stat_entries(stats)
    script_of = {(e["kind"], e["what"]): e["script"] for e in stat_entries}
    stat_hits: dict[int, list] = {}  # claim n -> [(Stat, script)] major statistics that fail in its own sentence
    seen_stats = set()
    for k, st in enumerate(stats):
        if (st.kind, st.what, st.sid) in seen_stats:  # the same statistic in two sentences counts for both claims
            continue
        seen_stats.add((st.kind, st.what, st.sid))
        for c in checks:
            if st.sid and st.sid in _stated_sids(c) and not st.consistent:
                if st.severity == "major" and _states_reported(c.claim, st.reported):
                    stat_hits.setdefault(c.n, []).append((st, script_of.get((st.kind, st.what), "")))
                c.issues.append(f"{'Wording check' if st.kind in WORDING_KINDS else 'Arithmetic check'}: {st.what}.")
            elif st.kind == "trend" and re.search(r"[Pp]\s*[<=]", c.claim) and re.search(
                    r"increas|decreas|trend|higher|lower|incidence", c.claim, re.I):
                m = re.search(r"P = ([\d.e+-]+)$", st.what)
                pv = float(m.group(1)) if m else None
                thr = re.search(r"[Pp]\s*<\s*(0?\.\d+)", c.claim)
                if pv is not None and thr and pv < float(thr.group(1)):
                    c.data.append({"number": f"P<{thr.group(1)}", "how": "recomputed",
                                   "cite": f"{st.cite[:-1]} · trend test recomputed: P = {pv:.2g}]",
                                   **({"rough": st.rough} if st.rough else {})})
    # figures read from the page image, by a model that sees pictures (see figures.py)
    try:
        from .figures import figure_checks

        figure_checks(llm, paper, doc, checks, pid, paper_rel)
    except Exception as e:
        warn(f"figures: {type(e).__name__}: {str(e)[:160]}")
    # model-written issues that are unfounded (a figure the paper states elsewhere, an OCR variant, rounding, an
    # "overstated" P the recomputation shows understated) are dropped before anything is built on them
    understated = any(not st.consistent and "understates" in (st.direction or st.what) for st in stats)
    for c in checks:
        own_sids = {x for s_ in c.stated_at for m in [_SID.search(s_)] if m for x in [m.group(1)]}
        c.issues = [i for i in c.issues if i.startswith(_KEPT_ISSUES) or " proposed by the model " in i
                    or not unfounded(i, doc, own_sids, understated)]
    # the status in the hackathon's words is set by refresh_status once every check is in; the verdict stays as judged
    try:
        from .methods import concerns as method_concerns

        mconc = method_concerns(doc, pid, paper_rel)
    except Exception as e:
        warn(f"methods: {e}")
        mconc = []
    code = check_code(folder, bundle, run_code)
    notes = availability_notes(folder, bundle.docs)
    corrections = [k for k, d in supp_docs.items() if re.search(r"correct|erratum|retract", k + " " + d.title, re.I)]

    # ---------------- reporting gaps: documented problems vs missing information
    problems, missing = [], []
    # a retracted paper: the PDF says so on its first page ("RETRACTED: ...", a retraction notice)
    retracted = next((s for s in doc.sentences if s.page <= 1 and (re.search(r"\bRETRACTED\b", s.text) or re.search(
        r"\b(?:this|the) (?:article|paper) (?:has been|was|is) retracted\b|\bretraction notice\b", s.text, re.I))),
        None) or (re.search(r"\bRETRACTED\b", doc.title or "") and doc.sentences[0] if doc.sentences else None)
    if retracted:
        problems.append({"text": "The paper is marked as retracted: its findings should not be relied on.",
                         "cite": cite_sentence(pid, doc, retracted.id, paper_rel)})
    for c in checks:
        for d in c.data:
            if str(d.get("how", "")).startswith("conflict"):
                problems.append({"text": f"Claim {c.n}: the paper reports {d['number']} but the data hold "
                                         f"{d['how'].split('hold ')[-1]}.", "cite": d["cite"]})
        if c.verdict == "Not supported":
            problems.append({"text": f"Claim {c.n} is contradicted by the evidence: {c.claim}",
                             "cite": (c.evidence[0]["cite"] if c.evidence else (c.stated_at or [""])[0])})
        for i in _shown_issues(c.__dict__):
            if i.startswith(("Causal wording", "Absolute wording")):
                problems.append({"text": f"Claim {c.n}: {i}", "cite": (c.stated_at or [""])[0]})
            elif i.startswith("Numbers not found"):
                missing.append({"text": f"Claim {c.n}: {i}", "cite": (c.stated_at or [""])[0]})
        if c.verdict == "Cannot be assessed":
            missing.append({"text": f"Claim {c.n} cannot be checked against the material provided: {c.claim}",
                            "cite": (c.stated_at or [""])[0]})
    for ch in bundle.checks:
        if not ch.ok:
            problems.append({"text": f"Data inconsistency: {ch.what} ({ch.detail})", "cite": cite_data(pid, ch.where)})
    reported_stats = set()
    for st in stats:
        if st.consistent or (st.kind, st.what) in reported_stats:
            continue
        reported_stats.add((st.kind, st.what))
        # every failed check is a documented problem (a minor one too: it was found, it is not "missing"); a word
        # that does not fit its numbers ("a majority" of 50%) is a wording problem, not arithmetic
        hit_claims = [c.n for c in checks if any((h[0].kind, h[0].what) == (st.kind, st.what) for h in stat_hits.get(c.n, []))]
        if st.kind in WORDING_KINDS:
            problems.append({"text": f"Wording: {st.what}.", "cite": st.cite})
            continue
        problems.append({"text": f"Statistics do not add up: {st.what}" +
                               (f" (claim {', '.join(map(str, hit_claims))}: CONTRADICTED)" if hit_claims else "") + ".",
                       "cite": st.cite})
    for k in corrections:
        d = supp_docs[k]
        said = [s for s in d.sentences if s.kind == Kind.TEXT and _CORRECTS.search(s.text)]
        # shown from the start of each sentence (a line break may have cut "... next to the P / Value column head
        # should be deleted") and cut after a whole sentence
        chunks = list(dict.fromkeys(_from_sentence_start(d, s) for s in said))
        chunks = [x for x in chunks if not any(x != y and x in y for y in chunks)]
        body = _whole_sentences(" ".join(chunks), 500) or \
            _whole_sentences(" ".join(s.text for s in d.sentences if s.kind == Kind.TEXT), 400)
        ccite = cite_sentence(pid, d, said[0].id, k) if said else f"[{pid} · {k} · p. 1]"
        full = {s.id: _from_sentence_start(d, s) for s in said}  # each sentence from its real start
        # "These errors have been corrected online" says nothing about what was corrected: it touches no finding
        findings_touched = [s for s in said if not (_ADMIN_ONLY.search(full[s.id]) or _CORR_BOILERPLATE.search(full[s.id]))
                            or figure_refs(full[s.id]) or re.search(r"\d+\.\d|\d+\s*%", full[s.id])]
        if said and not findings_touched:
            missing.append({"text": f"Published correction of administrative content only (funding, acknowledgements, "
                                    f"affiliations); no effect on the findings: {_whole_sentences(body, 300)}",
                            "cite": ccite, "kind": "context"})
            continue
        if findings_touched:  # what touches the findings is shown first (the funding note after it, if room is left)
            first = [x for x in chunks if any(full[s.id] in x or x in full[s.id] for s in findings_touched)]
            body = _whole_sentences(" ".join(first + [x for x in chunks if x not in first]), 500) or body
            ccite = cite_sentence(pid, d, findings_touched[0].id, k)
        said = findings_touched
        refs = set().union(*(figure_refs(full[s.id]) for s in said)) if said else set()
        parts = [p_ for s in said for p_ in re.split(r"(?<=[.!?])\s+(?=[A-Z])", full[s.id])]
        drawn = {r for r in refs if _redraw_only(r, parts)}  # only redrawn: no reported number changes
        # each change of the correction: already in the supplied paper, a redraw, a deleted symbol, or a real change
        pieces = [x for p_ in parts for x in re.split(r",\s+and\s+|;\s+", p_) if x.strip()]
        shown_ = {x: _already_in_paper(x, doc) for x in pieces}
        real = [x for x in pieces if not shown_[x] and not _COSMETIC.search(x) and not _CORR_BOILERPLATE.search(x)
                and not (figure_refs(x) and figure_refs(x) <= drawn)
                and not (_ADMIN_ONLY.search(x) and not figure_refs(x))]
        already = [v for v in shown_.values() if v]
        if already and not real:
            missing.append({"text": "A published correction: the supplied paper already shows its corrected value(s) ("
                                    + ", ".join(already) + ")" + ("; it also redraws " + ", ".join(
                                        _with_panels(r, parts) for r in sorted(drawn)) if drawn else "")
                                    + f"; no reported number of the supplied paper changes: {_whole_sentences(body, 300)}",
                            "cite": ccite, "kind": "context"})
            refs = drawn  # only the redraw notes below
        elif refs and drawn == refs and not any(_NUMBER_CHANGE.search(p_) for p_ in parts if not figure_refs(p_)):
            missing.append({"text": "A published correction redraws " + ", ".join(_with_panels(r, parts) for r in sorted(refs))
                                    + f"; no reported number changes: {_whole_sentences(body, 300)}", "cite": ccite,
                            "kind": "context"})
        else:
            problems.append({"text": f"A published correction changes the paper: {body}", "cite": ccite})
        for c in checks:  # claims that rest on a corrected table or figure
            texts = [c.claim] + [e["quote"] for e in c.evidence]
            hit = refs & set().union(*(figure_refs(x) for x in texts))
            # a correction of panel A does not touch a claim whose evidence and data are panel B's
            hit = {r for r in hit if not _other_panel(r, parts, texts, [x.get("cite", "") for x in c.data])}
            for r in sorted(hit & drawn):
                c.notes.append(f"The published correction's change to {_with_panels(r, parts)} is a redraw and does not "
                               f"change this claim's numbers ({k}).")
            hit -= drawn
            # a correction that only swaps the labels of named columns ("the column labels X and Y were reversed")
            # touches a claim only if the claim names those columns
            for r in sorted(hit):
                about = [x for x in parts if r in figure_refs(x)]
                swapped = [q.group(1) for x in about for m in [_SWAPPED_LABELS.search(x)] if m
                           for q in re.finditer(r"[‘'\"“]([^‘’'\"“”]{2,60})[’'\"”]", m.group(1))]
                said_ = re.sub(r"[._\s]+", " ", " ".join(texts)).lower()
                if about and all(_RELABEL.search(x) for x in about) and swapped and not any(
                        re.search(rf"\b{re.escape(re.sub(r'[._\s]+', ' ', w).lower().strip())}\b", said_)
                        for w in swapped):
                    c.notes.append(f"The published correction swaps column labels of {_ref_label(r)} "
                                   f"({', '.join(dict.fromkeys(swapped))}); this claim does not name those columns ({k}).")
                    hit = hit - {r}
            if hit:
                c.issues.append(f"Rests on {', '.join(_ref_label(r) for r in sorted(hit))}, which a published correction "
                                f"changes ({k}).")
                problems.append({"text": f"Claim {c.n} rests on {', '.join(_ref_label(r) for r in sorted(hit))}, changed by "
                                         "the published correction.",
                                 "cite": (c.stated_at or [""])[0]})
    for f, why in bundle.unread:
        missing.append({"text": f"{f}: {why}", "cite": f"[{pid} · {f}]"})
    for n in notes:
        missing.append({"text": "Not in the supplied folder (its README): " + n["note"], "cite": f"[{pid} · {n['cite']}]",
                        "kind": "availability"})
    for e in code:
        if e["status"] in ("failed", "not run"):
            missing.append({"text": f"Code {e['file']} {e['status']}: {e['detail']}".strip(), "cite": f"[{pid} · {e['file']}]"})
    for rel in sorted(transcribed):
        src = sources.get(f"{pid}/{rel}", {})
        missing.append({"text": f"{rel} was extracted from the paper itself ({src.get('description', '').strip()}): "
                                "agreement with it confirms the transcription, not an independent analysis.",
                        "cite": f"[{pid} · sources.csv · {rel}]", "kind": "context"})
    if not bundle.tables and not bundle.code_files:
        missing.append({"text": "No data tables or code were provided: numerical results could only be checked "
                                "against the paper's own text and tables.", "cite": f"[{pid}]"})
    # a paper the system could not read is never accepted: say so instead of judging what was not read
    unreadable = not_reviewable(doc, checks, paper_rel)
    for why_not in unreadable:
        missing.insert(0, {"text": f"Not reviewable: {why_not}.", "cite": f"[{pid} · {paper_rel}]"})
    if not unreadable and scanned_note(doc, paper_rel):
        missing.insert(0, {"text": scanned_note(doc, paper_rel), "cite": f"[{pid} · {paper_rel}]", "kind": "context"})

    # ---------------- questions for the authors
    stat_questions = []
    asked = set()
    for st in stats:  # every statistic that does not add up, with its numbers and the script that redoes it
        if st.consistent or (st.kind, st.what) in asked:
            continue
        asked.add((st.kind, st.what))
        on = [c.n for c in checks if any((h[0].kind, h[0].what) == (st.kind, st.what) for h in stat_hits.get(c.n, []))]
        stat_questions.append(stat_question(st, script_of.get((st.kind, st.what), ""), on))
    questions = []
    for c in checks:
        if c.verdict == "Not supported":
            questions.append(f"Claim {c.n} ({_short(c.claim)}) conflicts with the evidence cited in the review: "
                             "which value is correct, and how was it derived?")
        elif c.verdict == "Cannot be assessed":
            questions.append(f"What data or analysis supports claim {c.n} ({_short(c.claim)})?")
        elif any(i.startswith("Causal wording") for i in c.issues):
            questions.append(f"Claim {c.n} uses causal language; which part of the design supports causation "
                             "rather than association?")
    for ch in bundle.checks:
        if not ch.ok:
            questions.append(f"Please reconcile {ch.where}: {ch.detail}.")
    if any("published correction changes" in p_["text"] for p_ in problems):
        questions.append("Which conclusions, if any, change after the published correction?")
    if bundle.unread or notes:  # ask only for what the folder lacks: data it does hold are not asked for again
        questions.append("Can the participant-level data and analysis code be shared so the main results can be "
                         "reproduced end to end?" if not bundle.tables else
                         "Can the analysis code be shared, and the data the supplied files do not hold, so the main "
                         "results can be reproduced end to end?")
    questions += [m.question for m in mconc]
    if unreadable:
        questions.insert(0, _unreadable_question(paper_rel, any("scanned" in w for w in unreadable)))
    questions = list(dict.fromkeys(questions))[:10]
    if llm and not unreadable:
        asked_ = author_questions(llm, doc.title, checks, problems,
                                  [m for m in missing if m.get("kind") not in ("availability", "context")])
        by_n_ = {c.n: c for c in checks}
        kept_ = []
        for q in asked_:  # the model's questions, less the unfounded ones (see unfounded)
            sids = {x for n_ in _claim_of_question(q) if n_ in by_n_ for s_ in by_n_[n_].stated_at
                    for m in [_SID.search(s_)] if m for x in [m.group(1)]}
            if not unfounded(q, doc, sids, understated, question=True):
                kept_.append(q)
        questions = kept_ or questions
    asked_nums = {x for st in stats if not st.consistent and st.reported and stat_questions
                  for x in _num_of(st.reported) if "." in x}  # "Z = 2.44": a decimal, not a bare count
    questions = [q for q in questions if not (asked_nums & _num_of(q))]  # the statistic's own question covers it
    questions = list(dict.fromkeys(stat_questions + questions))

    # ---------------- recommendation: written by refresh_status from the finished dict (statuses, counts, reason)
    counts = {v: sum(1 for c in checks if c.verdict == v) for v in VERDICTS}
    key = _key_findings(checks, problems)
    recommendation = ({"decision": NOT_REVIEWABLE, "confidence": "low",
                       "reason": "Not reviewable: " + "; ".join(unreadable) + "."} if unreadable else
                      {"decision": "", "confidence": "", "reason": ""})

    data_check = {
        "verified": [{"what": c.what, "cite": cite_data(pid, c.where)} for c in bundle.checks if c.ok],
        "failed": [{"what": c.what, "detail": c.detail, "cite": cite_data(pid, c.where)} for c in bundle.checks if not c.ok],
        "reproduced_numbers": [{"claim": c.n, **d} for c in checks for d in c.data
                               if not str(d.get("how", "")).startswith("conflict")],
        "conflicts": [{"claim": c.n, **d} for c in checks for d in c.data if str(d.get("how", "")).startswith("conflict")],
        "recomputations": [{"claim": c.n, **{k: v for k, v in c.recomputed.items()}} for c in checks if c.recomputed],
        "statistics": stat_entries,
        "could_not_run": [{"file": f, "why": w} for f, w in bundle.unread] +
                         [{"file": e["file"], "why": e["detail"] or e["status"]} for e in code
                          if e["status"] != "ran" and not e["file"].startswith("fetched/")] +
                         ([{"file": "fetched/ (" + str(sum(e["file"].startswith("fetched/") for e in code)) + " code files)",
                            "why": "code fetched from the repository the paper cites: read, not run"}]
                          if any(e["file"].startswith("fetched/") for e in code) else []),
        "fetched": _fetched_summary(folder),
        "code": code,
        "files_read": sorted({t.file for t in bundle.tables}),
        "file_sources": {rel: sources.get(f"{pid}/{rel}", {}).get("material_type", "") for rel in sorted({t.file for t in bundle.tables})},
        "tables_read": [{"table": t.id, "rows": len(t.rows), "columns": len(t.header)} for t in bundle.tables],
        "supplements_read": sorted(supp_docs),
    }
    out = {
        "paper_id": pid,
        "title": _title(folder, doc),
        "key_findings": key,
        "paper_file": paper_rel,
        "backend": getattr(llm, "name", "rules") if llm else "rules",
        "summary": make_summary(doc, llm),
        "claims": [c.__dict__ for c in checks],
        "status_counts": {s: 0 for s in STATUSES},
        "data_and_code_check": data_check,
        "retracted": bool(retracted),
        "reporting_gaps": {"documented_problems": problems, "missing_information": missing,
                           "methods_concerns": [{"kind": m.kind, "text": m.text, "severity": m.severity,
                                                 "cites": m.cites} for m in mconc]},
        "questions_for_authors": questions,
        "recommendation": recommendation,
        "stats": {"seconds": round(time.time() - t0, 1), "sentences": len(doc.sentences),
                  "pages": max((s.page for s in doc.sentences), default=0), "verdicts": counts,
                  "statuses": {s: 0 for s in STATUSES}, "scanned_pages": getattr(doc, "scanned_pages", 0)},
        "_doc": doc,  # kept in memory for the collection summary; not serialised
    }
    refresh_status(out)
    # a second look over the whole paper for the claims only their own sentence states (see fullpaper.py)
    if llm and not unreadable and os.environ.get("PAPERAUDIT_FULLPAPER", "1").strip() != "0":
        from .fullpaper import targets_of

        targets = targets_of(out["claims"], CIRCULAR)
        if targets:
            try:
                from .fullpaper import second_look

                if second_look(llm, doc, out["claims"], pid, paper_rel, targets, supp_docs):
                    from .fullpaper import figure_look

                    figure_look(llm, paper, doc, out["claims"], pid, paper_rel)  # parts only a figure shows
                    refresh_status(out)
            except Exception as e:
                warn(f"full-paper look: {type(e).__name__}: {str(e)[:160]}")
    # the expert assessment: the strongest model's critique, every point quoting the sentence it rests on
    if llm and not unreadable and os.environ.get("PAPERAUDIT_SENIOR", "1").strip() != "0":
        try:
            from .senior import senior_review

            x = senior_review(llm, doc, out, pid, paper_rel)
            if x:
                out["expert"] = x
                refresh_status(out)  # the recommendation weighs the expert's conclusion
        except Exception as e:
            warn(f"expert assessment: {type(e).__name__}: {str(e)[:160]}")
    # the authors' code against what the paper says was done, each point traced to a sentence and a code line
    if llm and not unreadable and bundle.code_files and os.environ.get("PAPERAUDIT_CODECHECK", "1").strip() != "0":
        try:
            from .codecheck import code_against_methods

            cm = code_against_methods(llm, doc, folder, bundle.code_files, pid, paper_rel)
            if cm and (cm["differ"] or cm["agree"]):
                out["code_vs_methods"] = cm
        except Exception as e:
            warn(f"code against methods: {type(e).__name__}: {str(e)[:160]}")
    return out


def not_reviewable(doc: Document, checks: list, paper_rel: str) -> list[str]:
    """Why the paper could not really be read (empty when it could): no claim extracted, or most pages scanned
    images without a text layer. A short paper whose claims were judged is reviewable, however short."""
    out = []
    scanned, pages = getattr(doc, "scanned_pages", 0) or 0, getattr(doc, "page_count", 0) or 0
    n_text = sum(1 for s in doc.sentences if s.kind == Kind.TEXT)
    # image-only pages (figure plates appended to a text paper) do not make it unreviewable when its text was read:
    # only when they are most of the pages and too little text could be read
    if scanned and pages and 2 * scanned > pages and n_text < _MIN_SENTENCES:
        out.append(f"{scanned} of {pages} pages of {paper_rel} are scanned images without a text layer, "
                   "and no OCR was available to read them")
    if not checks:
        out.append(f"no main claim could be extracted from {paper_rel}")
        if n_text < _MIN_SENTENCES:  # context for the reader: why nothing could be extracted
            out.append(f"only {n_text} readable sentence(s) of text could be read from it")
    return out


def scanned_note(doc: Document, paper_rel: str) -> str:
    """A note for Missing information when some pages are images without a text layer but the text was judged."""
    scanned, pages = getattr(doc, "scanned_pages", 0) or 0, getattr(doc, "page_count", 0) or 0
    if not scanned:
        return ""
    return (f"{scanned} of {pages} pages of {paper_rel} are images without a text layer (figures or scanned pages); "
            "their content could not be read, and the review rests on the text pages.")


def _unreadable_question(paper_rel: str, scanned: bool) -> str:
    """The question to the authors about a paper that could not be reviewed, worded for its kind of file."""
    if paper_rel.lower().endswith(".pdf"):
        if scanned:
            return f"Can {paper_rel} be provided as a PDF with a text layer (or as source text), so that it can be reviewed?"
        return (f"Can a version of {paper_rel} with a complete text layer, or the article's source text, be provided? "
                "No main claim could be extracted from it.")
    return (f"Can the full article be provided in place of {paper_rel}, which states no result that could be "
            "extracted and checked?")


# rival explanations, by kind and by direction (is the recomputed statistic larger or smaller than the published
# one?); only explanations that move the number the way it actually differs
_STAT_HYPOTHESES = {
    # (a "± per chromosome rather than per person" explanation is not offered: moving between the two bases changes
    # a standard error by √2 at most, never by the factor a Z of half the size would need)
    ("two-estimates", "larger"): "Was the Z computed with another test or formula (for example on the allele or "
                                 "patient counts, with a continuity correction or a pooled variance) or on other counts? "
                                 "Or is it a typographical error?",
    ("two-estimates", "smaller"): "Were the ± values standard deviations rather than standard errors (that would "
                                  "make the published Z the larger one), was the Z computed with another test, or is it "
                                  "a typographical error?",
    ("two-estimates", ""): "Was the Z computed with another test or on other counts, or is it a typographical error?",
    ("test-vs-P", "smaller"): "Was the P computed with another test, fewer degrees of freedom or a correction (for "
                              "example for multiple testing or continuity), or is it a typographical error?",
    ("test-vs-P", "larger"): "Was a one-sided P, more degrees of freedom or another test used, or is it a "
                             "typographical error?",
    ("test-vs-P", ""): "Was another test or another number of degrees of freedom used, or is it a typographical error?",
    ("ci", ""): "Does the interval come from another model or scale than the estimate (SD in place of SE?), or is it a "
                "typographical error?",
    ("k-of-n", ""): "Was another denominator used (for example after excluding missing values), or is it a "
                    "typographical error?",
}


def _last_number(s: str) -> float | None:
    m = re.findall(r"[-]?\d+(?:\.\d+)?(?:e[-+]?\d+)?", s or "")
    return float(m[-1]) if m else None


def _stat_sign(st) -> str:
    """Is the recomputed statistic "larger" or "smaller" than the published one ("" when it cannot be told)?
    Z for two estimates, P for a test statistic against its P."""
    if getattr(st, "sign", ""):
        return st.sign
    rec = _last_number(st.recomputed)
    if st.kind == "test-vs-P":
        m = re.search(r"[Pp]\s*[<>=≤≥]\s*(0?\.\d+|\d(?:\.\d+)?)", st.reported or "")
        rep = float(m.group(1)) if m else None
    else:
        rep = _last_number(st.reported)
    if rec is None or rep is None or abs(rec) == abs(rep):
        return ""
    return "larger" if abs(rec) > abs(rep) else "smaller"


def _hypotheses(st) -> str:
    sign = _stat_sign(st) if st.kind in ("two-estimates", "test-vs-P") else ""
    h = _STAT_HYPOTHESES.get((st.kind, sign)) or _STAT_HYPOTHESES.get((st.kind, ""))
    if not h:
        h = "Which value is correct, or is it a typographical error?"
    note = getattr(st, "note", "") or ""
    if note:  # a checkable observation about the inputs comes before the rival explanations
        h = note[0].upper() + note[1:] + ". " + h
    return h


WORDING_KINDS = ("majority",)  # checks of a word against its numbers, not of arithmetic


def stat_question(st, script: str, claims: list[int]) -> str:
    """A question for the authors about one statistic that does not add up: the numbers, recomputed vs published,
    the script that redoes it and the usual rival explanations."""
    if st.kind in WORDING_KINDS:
        return f"{st.what[0].upper() + st.what[1:]}: is \"a majority\" the intended word? {st.cite}"
    what = st.what[: -len(st.direction) - 2] if st.direction and st.what.endswith(st.direction) else st.what
    nums = (f"recomputed {st.recomputed} against the published {st.reported}" if st.recomputed and st.reported
            else f"published {st.reported}" if st.reported else "")
    head = f"Claim {', '.join(map(str, claims))}: " if claims else ""
    return (f"{head}{what}" + (f" ({nums}" + (f"; {script}" if script else "") + ")" if nums else
                               (f" ({script})" if script else "")) + ". "
            + _hypotheses(st) + f" {st.cite}")


QUESTIONS_SYSTEM = """You are a peer reviewer writing the "Questions for the authors" section of a review.
You get the paper's main claims with the verdict of an automated evidence check, and the problems and missing
information it found. Write 3 to 7 specific questions that the authors could answer to resolve them. Each
question names the claim number(s) or the file it is about, asks for something concrete (a number, an analysis,
a dataset, a justification) and is one sentence. Do not ask about claims that were fully supported unless a
problem concerns them. Do not invent facts that are not in the input.
The automated check saw only a few passages per claim: never tell the authors that a number or word is missing
from the paper, never ask them to cite or point to a passage, and never ask about text-extraction (OCR) variants,
files the check could not open, rounding (4.1% written as 4%), or whether a published correction was applied.
Answer with JSON only: {"questions": ["...", "..."]}"""


# ----------------------------------------------------------------- what the model may not put to the authors

# what the tool's own reading cannot see: OCR variants, files it could not open (a limit of the tool, not the paper's)
_TOOL_LIMIT = re.compile(r"\bOCR\b|\bartifacts?\b|\bartefacts?\b|transcription variant|\brenders? (?:the|it)\b|"
                         r"\brendered as\b|\bbinary\b|cannot be (?:read|opened)|could not be (?:read|opened)|"
                         r"\bnative R\b|\.rda\b|file format", re.I)
# a gap in what the tool retrieved, not in the paper ("the passages do not ...", "not found in the cited evidence")
_RETRIEVAL = re.compile(r"\bpassages?\b|\bcited evidence\b|\bprovided evidence\b|\bthis document\b|"
                        r"\bevidence (?:given|provided|cited)\b|\bretrieved\b", re.I)
# says something is absent from the paper
_ABSENT = re.compile(r"only in the abstract|appears? only|\bnot (?:present|reported|stated|given|provided|"
                     r"documented|specified|mentioned|found|shown|explicitly|reproduced|use)\b|\bno (?:passage|explicit)\b|"
                     r"\bmissing\b|\babsent\b|\bdo(?:es)? not (?:use|report|state|give|provide|specify|mention|include)\b|"
                     r"where in the (?:manuscript|paper)|\bplease cite\b|\bomits?\b", re.I)
# asks the authors to confirm a published correction: the supplied paper shows the corrected version, or not
_CONFIRM_CORRECTION = re.compile(r"\b(?:confirm|have|has)\b.{0,120}\bcorrected\b", re.I)
# says the wording overstates the significance of a result
_OVERSTATES = re.compile(r"\boverstat\w*|\bhighly significant\b|\btoo strong\b|\btone down\b|"
                         r"\bonly loosely\b|\bnot strongly\b", re.I)
_DIFFER_WORDS = re.compile(r"\b(?:exceed\w*|inconsisten\w*|differ\w*|mismatch\w*|discrepan\w*|contradict\w*|"
                           r"larger than|smaller than|higher than|lower than)\b", re.I)
_LEAD = re.compile(r"^\s*(?:claims?\s+[\d,\s]+(?:and\s+\d+)?\s*:|documented problems\s*:|problem\s+\S+\s*:)\s*", re.I)
_KEPT_ISSUES = ("Arithmetic check", "Wording check", "Figure check", "Data conflict", "Numbers not found", "Causal wording", "Absolute wording")


def _round_to(value: str, like: str) -> str:
    dec = len(like.split(".")[1]) if "." in like else 0
    return f"{float(value):.{dec}f}"


# the check saying the extracted claim misreads its own source sentence ("the claim misreads 'present in all degrees
# of processing'"): a fault of the extraction, never of the paper
_MISREAD = re.compile(r"\b(?:the claim|claim's wording|as (?:extracted|worded|phrased))\b.{0,40}?\b(?:misread\w*|misstat\w*|"
                      r"misrepresent\w*|mis-?paraphras\w*|rewords?|overgenerali[sz]\w* the (?:sentence|paper's wording))|"
                      r"\bmisreads?\b", re.I)


# a model's own words that the two figures may both be right ("the six may exclude the hypermutated sample")
_RECONCILED = re.compile(r"\b(?:may|might|could|possibly|presumably|likely|probably)\b.{0,80}?"
                         r"\b(?:exclud\w*|omit\w*|refer\w*|reflect\w*|explain\w*|reconcil\w*|account\w*|"
                         r"correspond\w*|differ\w* (?:quantit|subgroup|sample|denominator))", re.I)


def _rounding_pair(text: str) -> bool | None:
    """True when the two figures of one sentence differ only by rounding, False when they differ, None when the
    sentence does not hold exactly two."""
    nums = re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)\s?%", text) or re.findall(r"(?<![\w.])(\d+\.\d+|\d+)(?![\w.])", text)
    uniq = list(dict.fromkeys(nums))
    if len(uniq) != 2:
        return None
    a, b = uniq
    dec = lambda x: len(x.split(".")[1]) if "." in x else 0  # noqa: E731
    short, long_ = (a, b) if dec(a) <= dec(b) else (b, a)
    return short != long_ and _round_to(long_, short) == f"{float(short):.{dec(short)}f}"


def _rounding_only(text: str) -> bool:
    """A "mismatch" between figures that is only rounding ("4.1% exceeds the 'at most 4%'"): every sentence that
    says two figures differ holds a pair that rounds to each other (4.1 written to whole percent is 4)."""
    said = [x for x in re.split(r"(?<=[.;])\s+", text) if _DIFFER_WORDS.search(x)]
    pairs = [_rounding_pair(x) for x in said]
    pairs = [p for p in pairs if p is not None]
    return bool(pairs) and all(pairs)


def unfounded(text: str, doc: Document, own_sids: set[str] | None = None, understated: bool = False,
              question: bool = False) -> str:
    """Why a model-written issue or question for the authors is unfounded ("" when it stands):
    "tool": about the tool's own reading (OCR variants, a file it could not open);
    "correction": asks to confirm a published correction;
    "understated": calls a result overstated while the recomputed statistics show the paper understates it;
    "rounding": a mismatch that is only rounding;
    "found": says a figure or word is absent, and the paper states it in another sentence;
    "retrieval": says what the tool's retrieved passages lack (an issue), or asks about them (a question): the
    tool saw a few passages, not the whole paper."""
    t = _LEAD.sub("", text or "")
    if _TOOL_LIMIT.search(t):
        return "tool"
    if _CONFIRM_CORRECTION.search(t):
        return "correction"
    if understated and _OVERSTATES.search(t):
        return "understated"
    if _rounding_only(t):
        return "rounding"
    if _ABSENT.search(t):
        own = own_sids or set()
        others = [x.text for x in doc.sentences if x.id not in own] if doc else []
        nums = _num_of(re.sub(r"\(\s*\d{1,3}(?:\s*[,–-]\s*\d{1,3})*\s*\)|\bref(?:erence)?s?\.?\s*\d+", " ", t))
        words = [w for w in re.findall(r"['‘’\"“”]([A-Za-z][A-Za-z -]{3,30})['‘’\"“”]", t) if len(w.split()) <= 3]
        if nums and any(nums & _num_of(x) for x in others):
            return "found"
        if words and any(re.search(rf"\b{re.escape(w)}\b", x, re.I) for w in words for x in others):
            return "found"
    if _RETRIEVAL.search(t) and (question or _ABSENT.search(t)):  # "the passages do not report ...": the
        return "retrieval"  # tool saw a few passages, so their silence says nothing of the paper
    return ""


def _claim_of_question(q: str) -> list[int]:
    m = re.match(r"\s*claims?\s+([\d,\s]+(?:and\s+\d+)?)", q, re.I)
    return [int(x) for x in re.findall(r"\d+", m.group(1))] if m else []


def author_questions(llm: LLM, title: str, checks: list, problems: list, missing: list) -> list[str]:
    lines = [f"Title: {title}", "", "Claims:"]
    for c in checks:
        shown = _shown_issues(c.__dict__)  # as the dossier shows them: no "not found" figure the paper states elsewhere
        extra = ("; issues: " + " | ".join(shown)) if shown else ""
        lines.append(f"{c.n}. [{c.verdict}] {c.claim}{extra}"[:500])
    lines += ["", "Documented problems:"] + [f"- {p['text']}"[:400] for p in problems] or ["- none"]
    lines += ["", "Missing information:"] + [f"- {m['text']}"[:300] for m in missing[:12]] or ["- none"]
    try:
        r = llm.complete_json(QUESTIONS_SYSTEM, "\n".join(lines), max_tokens=1200)
    except Exception as e:
        warn(f"questions: {e}")
        return []
    qs = r.get("questions", []) if isinstance(r, dict) else r if isinstance(r, list) else []
    return [str(q).strip() for q in qs if isinstance(q, str) and 15 <= len(q) <= 400][:7]


_ADMIN_ONLY = re.compile(r"acknowledg|funding|grant|supported (?:in part )?by|affiliation|author (?:name|list)|"
                         r"competing interest|spelling of|e-?mail", re.I)
# "These errors have been corrected online", "Both the table and the figure have been corrected at": says that, not what
_CORR_BOILERPLATE = re.compile(r"\b(?:has|have) been corrected\b|\bcorrected (?:online|in the (?:html|pdf|online))|"
                               r"\bwe regret the errors?\b", re.I)
# a correction that changes a reported number, not only how a figure is drawn
_NUMBER_CHANGE = re.compile(r"should read|\bvalues?\b|\d+\.\d|\d+\s*%|\bP\s*[<=>]|\bestimates?\b|\bnumbers?\b|"
                            r"\bcounts?\b|\btotals?\b|\bmeans?\b|\bdata\b", re.I)
_DRAWING = re.compile(r"\b(curves?|axis|axes|labels?|labell?ed|legends?|colou?rs?|shad(?:ing|ed)|symbols?|lines?|"
                      r"arrows?|scale bars?|drawn|plotted|plots?|misaligned|tick marks?)\b", re.I)


def _from_sentence_start(d: Document, s: Sentence) -> str:
    """The sentence from its real start: earlier pieces that a line break cut off ("In Table 2, the footnote symbol
    next to the P" + "Value column head should be deleted, ...") are put back in front."""
    pos = next((i for i, x in enumerate(d.sentences) if x.id == s.id), None)
    text = s.text
    i = pos
    while i is not None and i > 0:
        prev = d.sentences[i - 1]
        if prev.kind != Kind.TEXT or re.search(r"[.!?:;)\]]\s*$", prev.text) or prev.page != s.page:
            break
        pieces = re.split(r"(?<=[.!?])\s+", prev.text.strip())
        text = pieces[-1] + " " + text  # only the last sentence of the piece before: the one that was cut
        if len(pieces) > 1:
            break
        i -= 1
    return text


def _whole_sentences(text: str, limit: int) -> str:
    """At most `limit` characters, cut after a whole sentence; a closing piece without its end (cut off in the
    file) is left out when whole sentences come before it."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", " ".join((text or "").split())) if p]
    out = []
    for p in parts:
        if len(" ".join(out + [p])) > limit:
            break
        out.append(p)
    if len(out) > 1 and not re.search(r"[.!?)\]]$", out[-1]):
        out.pop()
    if out:
        return " ".join(out)
    t = " ".join((text or "").split())
    return t if len(t) <= limit else t[: limit - 1].rsplit(" ", 1)[0] + "…"


def _panels(ref: str, texts) -> set[str]:
    """Panels of a figure or table named in the texts ("Figure 1, Panel A", "Fig. 1B" -> {"a"})."""
    out = set()
    for t in texts:
        for m in _CORR_REF.finditer(t or ""):
            r = _corr_ref_name(m)
            if r == ref and (m.group(3) or m.group(4)):
                out.add((m.group(3) or m.group(4)).lower())
    return out


def _redraw_only(ref: str, parts: list[str]) -> bool:
    """Do the correction's sentences about this figure only redraw it (curves, axis, labels, legend, colour)?"""
    if ref.startswith("table"):  # a table's labels or columns carry its data: never only a redraw
        return False
    about = [p for p in parts if ref in figure_refs(p)]
    return bool(about) and all(_DRAWING.search(p) and not _NUMBER_CHANGE.search(_CORR_REF.sub(" ", p)) for p in about)


def _with_panels(ref: str, parts: list[str]) -> str:
    return _ref_label(ref) + "".join(sorted(_panels(ref, parts))).upper()


def _other_panel(ref: str, parts: list[str], texts: list[str], data_cites: list[str]) -> bool:
    """The correction names a panel and the claim's evidence and data name only other panels of that figure."""
    corrected = _panels(ref, parts)
    if not corrected:
        return False
    used = _panels(ref, texts)
    for cite in data_cites:
        for f in _DATA_FILE.findall(cite):
            for m in _FILE_REF.finditer(Path(f).stem.lower()):
                r = f"{'table' if m.group(1).startswith('tab') else 'figure'} {m.group(2)}"
                if r == ref and m.group(3):
                    used.add(m.group(3))
    return bool(used) and not (used & corrected)


def _stat_entries(stats: list) -> list[dict]:
    out, seen = [], {}
    for st in stats:
        if (st.kind, st.what) in seen:  # the same statistic written again (abstract and results): where else it is
            e = seen[(st.kind, st.what)]
            if st.cite != e["cite"] and st.cite not in e.setdefault("also_at", []):
                e["also_at"].append(st.cite)
            continue
        n = len(out) + 1
        out.append({"kind": st.kind, "what": st.what, "consistent": st.consistent, "severity": st.severity,
                    "cite": st.cite, "script": f"reproduction/reproduce_{n:02d}.py" if st.script else "",
                    "reported": st.reported, "recomputed": st.recomputed, "direction": st.direction,
                    # no published value to compare with: a new computation, not a reproduction of the paper
                    "new_computation": not st.reported, "note": getattr(st, "note", ""),
                    "term": getattr(st, "term", ""), "rough": getattr(st, "rough", ""), "_code": st.script})
        seen[(st.kind, st.what)] = out[-1]
    return out


_RELATED = re.compile(r"\brelated (?:persons|individuals|participants|subjects|people)\b|\bpedigrees?\b|\bsiblings?\b|"
                      r"\bsibships?\b|\bkindreds?\b|\bfamilial\b|\b\d+ families\b|\beach family\b", re.I)


def _related_persons(doc: Document) -> str:
    """Why observations of this paper are not independent, from its own words ("" when it says nothing of it)."""
    hits = [s.text for s in doc.sentences
            if s.kind in (Kind.TEXT, Kind.CAPTION) and s.section != "references" and _RELATED.search(s.text)]
    if not hits:
        return ""
    if any(re.search(r"\baccounts? for\b|\baccounting for\b|\badjust\w* for\b", t, re.I) for t in hits):
        return "the paper accounts for related persons"
    return "the sample includes related persons"


def _title(folder: Path, doc: Document) -> str:
    """The paper's title: the folder README's first heading when there is one (PDF metadata titles are often
    'Science Journals — AAAS' or a cut-off first line), else what the PDF gives."""
    rd = folder / "README.md"
    if rd.exists():
        for line in rd.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return doc.title


def _key_findings(claims: list, problems: list) -> list[dict]:
    """The few things a reader must see first, most decisive first: data conflicts, contradicted claims,
    corrections that touch a result, headline claims that cannot be assessed. claims: ClaimCheck objects or the
    claim dicts of a dossier (with their status, once refresh_status has set it)."""
    out = []
    claims = [c.__dict__ if isinstance(c, ClaimCheck) else c for c in claims]
    for c in claims:
        for d in c.get("data") or []:
            if str(d.get("how", "")).startswith("conflict"):
                out.append((0, f"Claim {c['n']} reports {d['number']}; the data hold {d['how'].split('hold ')[-1]}.",
                            d["cite"]))
    for c in claims:
        if c.get("verdict") == "Not supported" and not any(str(d.get("how", "")).startswith("conflict")
                                                           for d in c.get("data") or []):
            out.append((1, f"Claim {c['n']} is contradicted by the paper's own evidence.",
                        (c["evidence"][0]["cite"] if c.get("evidence") else (c.get("stated_at") or [""])[0])))
    for p_ in problems:
        if "rests on" in p_["text"]:
            out.append((2, p_["text"], p_["cite"]))
        elif p_["text"].startswith("Statistics do not add up"):
            out.append((1, p_["text"], p_["cite"]))
    for c in claims:
        status = c.get("status") or STATUS_OF.get(c.get("verdict", ""), "")
        if status != "CANNOT BE ASSESSED" or not any("abstract" in s or "conclusion" in s
                                                      for s in c.get("stated_at") or []):
            continue
        if c.get("supported_by"):  # other VERIFIED claims of the paper back its finding: not a claim without support
            continue
        # what the tool found, never "the paper has no evidence"
        if c.get("basis") == "cited prior work" or c.get("raw_verdict") == "cited_external":
            what = "rests only on cited prior work, not on this paper's evidence"
        elif not c.get("evidence") and not c.get("data"):
            what = "— no passage matching this claim was found by the tool"
        else:  # passages are shown, but none backs it (its own sentence, a hedge, figures found nowhere else)
            what = "is stated, but the tool found no independent passage or data cell that checks it"
        out.append((3, f"Headline claim {c['n']} {what}: {_short(c.get('claim', ''), 110)}",
                    (c.get("stated_at") or [""])[0]))
    out.sort(key=lambda x: x[0])
    return [{"text": t_, "cite": c_} for _, t_, c_ in out[:5]]


def _short(t: str, n: int = 90) -> str:
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def _empty(pid: str, why: str) -> dict:
    """A paper that could not be read still gets a dossier (a missing dossier scores zero)."""
    return {"paper_id": pid, "title": pid, "paper_file": "", "backend": "none",
            "summary": f"The paper could not be reviewed: {why}.", "claims": [],
            "data_and_code_check": {"verified": [], "failed": [], "reproduced_numbers": [], "could_not_run": [],
                                    "code": [], "files_read": [], "tables_read": [], "supplements_read": []},
            "reporting_gaps": {"documented_problems": [], "missing_information": [{"text": why, "cite": f"[{pid}]"}]},
            "questions_for_authors": ["Please provide the paper in a readable format (PDF with a text layer)."],
            "recommendation": {"decision": NOT_REVIEWABLE, "confidence": "low", "reason": f"Not reviewable: {why}."},
            "status_counts": {s: 0 for s in STATUSES},
            "stats": {"seconds": 0, "verdicts": {v: 0 for v in VERDICTS}, "statuses": {s: 0 for s in STATUSES}},
            "_doc": None}


# ----------------------------------------------------------------- markdown

def front_page(d: dict) -> list[str]:
    """The first screen: the recommendation, the counts, the citation check and the three things that matter most
    (documented problems first, then the expert's major concerns). A Markdown block quote ("> " lines)."""
    r = d.get("recommendation") or {}
    sc = d.get("status_counts") or {}
    cc = d.get("citation_check") or {}
    head = []
    if r.get("decision"):
        head.append(f"**Recommendation: {r['decision']}**" + (f" (confidence {r['confidence']})" if r.get("confidence") else ""))
    if sc:
        head.append(" · ".join(f"**{sc.get(s, 0)}** {s}" for s in STATUSES))
    if cc.get("checked"):
        head.append(f"**{cc['confirmed']} of {cc['checked']} citations** re-opened in the source files and confirmed")
    top = [(k["text"], k["cite"]) for k in d.get("key_findings") or []
           if not k["text"].startswith("Headline claim")][:3]
    for m in (d.get("expert") or {}).get("major", []):
        if len(top) >= 3:
            break
        top.append((m["text"], m["cite"]))
    for k in d.get("key_findings") or []:
        if len(top) >= 3:
            break
        if k["text"].startswith("Headline claim"):
            top.append((k["text"], k["cite"]))
    if not head and not top:
        return []
    L = ["> " + h for h in head]
    if top:
        L += [">", "> **What matters most**"]
        L += [f"> {i}. {t} {c}" for i, (t, c) in enumerate(top, 1)]
    return L + [""]


def expert_markdown(x: dict | None) -> list[str]:
    """The senior reviewer's assessment (see senior.py): every point with the passage of the paper it rests on."""
    if not x or not (x.get("overall") or x.get("major") or x.get("strengths")):
        return []
    L = ["## Expert assessment", ""]
    if x.get("overall"):
        L += [x["overall"], ""]
    con = x.get("conclusion") or {}
    if con.get("text"):
        word = {"yes": "Yes", "partly": "Only in part", "no": "No"}.get(con.get("follows", ""), "")
        L += [f"**Do the conclusions follow from the evidence?** {word + '. ' if word else ''}{con['text']}"
              + (f" “{con['quote']}” {con['cite']}" if con.get("cite") else ""), ""]
    for key, label in (("major", "Major concerns"), ("minor", "Minor concerns"), ("strengths", "Strengths")):
        if x.get(key):
            L += [f"**{label}**", ""]
            L += [f"- {p['text']} “{p['quote']}” {p['cite']}" for p in x[key]]
            L.append("")
    if x.get("by"):
        L += [f"Written by {x['by']}; every point quotes the passage it rests on, and each quote was found again in "
              "the paper. It does not change any status above.", ""]
    return L


def to_markdown(d: dict) -> str:
    L = [f"# Review dossier — {d['paper_id']}", "", f"**{d['title']}**", ""]
    if d.get("judged_by"):
        L += [f"Verdicts by: {d['judged_by']}" + (" (rules only: no language model)" if d["judged_by"] == "rules" else ""), ""]
    L += front_page(d)
    if d["claims"]:  # one screen: every claim with its status, basis and page
        L += ["| # | Claim | Status | Basis | Page |", "|---|---|---|---|---|"]
        for c in d["claims"]:
            page = next((m.group(1) for s in c["stated_at"] for m in [re.search(r"· p\. (\d+)", s)] if m), "")
            cell = _short(c["claim"], 80).replace("|", "/")
            L.append(f"| {c['n']} | {cell} | {c.get('status') or STATUS_OF.get(c['verdict'], '')} | "
                     f"{c.get('basis', '')} | {page} |")
        L.append("")
    L += ["## Summary", "", d["summary"], ""]
    if d.get("key_findings"):
        L += ["**Key findings of this review**", ""]
        L += [f"- {k['text']} {k['cite']}" for k in d["key_findings"]]
        L.append("")
    L += expert_markdown(d.get("expert"))
    L += ["## Main claims", ""]
    for c in d["claims"]:
        L.append(f"{c['n']}. {c['claim']}  ")
        L.append(f"   Stated at {', '.join(c['stated_at']) or '(location not found)'}")
    L += ["", "## Evidence check", ""]
    stat_list = d.get("data_and_code_check", {}).get("statistics", [])
    peers_md = peer_context(d["claims"])
    for c in d["claims"]:
        status = c.get("status") or STATUS_OF.get(c["verdict"], c["verdict"])
        by_stats = c.get("basis") == "statistics recomputed" and status == "CONTRADICTED"
        L.append(f"### Claim {c['n']} — {status}")
        L.append("")
        # the text check (the verdict) is shown in words that cannot be mistaken for the status when they differ
        L.append(f"Basis: {c.get('basis') or 'text only'}" +
                 (f" · text check: {_TEXT_CHECK.get(c['verdict'], c['verdict'])}"
                  if status != STATUS_OF.get(c["verdict"], status) else ""))
        L.append("")
        if c.get("status_detail") and not by_stats and "Every figure of the claim is in one row" not in c["rationale"]:
            L.append(f"**{c['status_detail'][0].upper() + c['status_detail'][1:]}.**")
            L.append("")
        if c.get("why_not_assessed"):
            L.append(f"**Why it cannot be assessed:** {c['why_not_assessed']}")
            L.append("")
        rationale = c["rationale"]
        if is_in_part(c):  # "Verified in part" above already says it: not "only part of the claim" twice
            rationale = " ".join(x for x in re.split(r"(?<=\.)\s+", rationale) if x and x not in _PARTIAL_WHY)
        if by_stats:  # the passages state it, but its own statistics do not add up: say both, in one place
            own = [e for e in stat_list if c["n"] in (e.get("claims") or [])]
            nums = "; ".join(f"recomputed {e['recomputed']} against the published {e['reported']}"
                             for e in own if e.get("recomputed") and e.get("reported"))
            where = next((e["script"] for e in own if e.get("script")), "") or \
                c.get("status_detail", "").partition("see ")[2]
            rationale = (rationale.rstrip(" .") + (", but" if rationale.strip() else "The claim is stated, but")
                         + " its own statistics do not add up" + (f" ({nums})" if nums else "")
                         + (f": see {where}" if where else "") + ".")
        if str(c.get("basis", "")).startswith("statistics recomputed") and not by_stats and rationale.strip():
            rationale = "Text check: " + rationale  # the status comes from the statistics; this is the text alone
        if c.get("status_detail") != CIRCULAR and rationale.strip() and not c.get("supported_by"):
            L.append(rationale)  # (after the status in words, the text check would only repeat it)
        by_n = {x["n"]: x for x in d["claims"]}
        restating = _restating_sids(c, peers_md)
        independent = independent_evidence(c, peers_md)
        for k in c.get("supported_by") or []:
            if k in by_n:
                L.append(f"- supported by claim {k} (VERIFIED): “{by_n[k]['claim']}” {(by_n[k]['stated_at'] or [''])[0]}")
        for e in c["evidence"]:
            own = " (the claim's own sentence)" if _is_own_sentence(c, e) else ""
            role = e["role"]
            if not own and str(role).startswith("supports") and \
                    (_SID.search(e.get("cite", "")) or [None, None])[1] in restating:
                role = "the same statement as another claim (not independent)"
            elif str(role).startswith("supports") and (status == "CANNOT BE ASSESSED"
                                                       or not any(e is x for x in independent)):
                role = "related passage (not independent)"  # it does not check the claim: no "supports"
            L.append(f"- {role}{own}: “{e['quote']}” {e['cite']}")
        for nt in c.get("notes") or []:
            L.append(f"- note: {nt}")
        for x in c["data"]:
            tag = "data conflict" if str(x.get("how", "")).startswith("conflict") else "data"
            L.append(f"- {tag}: {x['number']}" + (f" ({x['how']})" if tag == "data conflict" else "") + f" {x['cite']}")
        for f in c.get("figure_checks") or []:
            word = {"supports": "shows it", "contradicts": "reads differently", "unclear": "does not show it"}.get(
                f["verdict"], f["verdict"])
            L.append(f"- figure check ({word}): {f.get('seen') or 'nothing readable'} {f['cite']}")
        for i in _shown_issues(c):
            L.append(f"- issue: {i}")
        L.append("")
    dc = d["data_and_code_check"]
    L += ["## Data and code check", ""]
    L.append("**Files read:** " + (", ".join(dc["files_read"] + dc["supplements_read"]) or "none"))
    L.append("")
    fx = dc.get("fetched") or []
    if fx:
        L += ["**Fetched (cited by the paper, not in its folder)**", ""]
        si = [x for x in fx if x["kind"] == "si"]
        for x in [x for x in fx if x["kind"] != "si"]:
            if x["kind"] == "request":  # a statement, not a source
                L.append(f"- {x['key']} available only on request from the authors: nothing public to fetch {x['cite']}")
                continue
            n = len(x.get("files") or [])
            what = (f"{n} file(s) fetched into `fetched/`" if n else
                    "nothing fetched (" + (x.get("error") or "; ".join((x.get("skipped") or [])[:2]) or "no usable file") + ")")
            L.append(f"- {x['kind']} {x['key']} ({x.get('url') or x['key']}): {what} {x['cite']}")
        if si:  # the paper's own supplementary files, one DOI each: one line
            got = [f for x in si for f in x.get("files") or []]
            left = len(si) - sum(1 for x in si if x.get("files"))
            L.append(f"- the paper's supplementary files ({len(si)} DOIs): {len(got)} fetched into `fetched/`"
                     + (f", {left} not kept (images, documents or failed downloads)" if left else "")
                     + f" {si[0]['cite']}")
        L.append("")
    L.append("**Verified**")
    L.append("")
    for v in dc["verified"][:25]:
        L.append(f"- {v['what']} {v['cite']}")
    for r in dc["reproduced_numbers"][:25]:
        verb = (f"consistent with a rough recomputation (assuming independent observations: {r['rough']}), "
                "not a reproduction" if r.get("how") == "recomputed" and r.get("rough") else
                "reproduced by recomputation from the data" if r.get("how") == "recomputed" else
                "matches the paper's own transcription of its table" if r.get("transcription") else "found in the data")
        L.append(f"- claim {r['claim']}: {r['number']} {verb} {r['cite']}")
    if not dc["verified"] and not dc["reproduced_numbers"]:
        L.append("- nothing could be recomputed from the material provided")
    sts = dc.get("statistics", [])
    if sts:
        L += ["", "**Statistics redone from the text and the data (no model)**", ""]
        for s_ in sts:
            if not s_["consistent"]:
                mark = "**does not add up**" if s_["severity"] == "major" else "does not add up"
            elif s_.get("new_computation", not s_.get("reported")):  # nothing published to compare it with
                mark = "new computation (not reported in the paper)"
            else:
                mark = "consistent"
            if s_.get("rough") and s_["consistent"]:  # never presented as a reproduction of the paper's analysis
                mark += f"; rough check assuming independent observations ({s_['rough']}), not a reproduction"
            backs = s_.get("backs_claims") or []
            L.append(f"- {s_['what']} — {mark}"
                     + (f" (backs claim {', '.join(map(str, backs))})" if backs else "")
                     + (f" · script `{s_['script']}`" if s_.get("script") else "") + f" {s_['cite']}")
    rec = dc.get("recomputations", [])
    # a claim another check already recomputed (statistics, a trend test) is not also listed as "not redone"
    redone = {c["n"] for c in d["claims"] if any(x.get("how") == "recomputed" for x in c.get("data") or [])}
    redone |= {n for s_ in sts for n in s_.get("backs_claims") or []}
    shown_rec = [r for r in rec if r["status"] in ("reproduced", "differs") or r["claim"] not in redone]
    if shown_rec:
        L += ["", "**Analyses redone from the data**", ""]
        for r in shown_rec:
            if r["status"] == "reproduced":
                L.append(f"- claim {r['claim']}: reproduced — {r['quantity']} = {r['value']:.4g} "
                         f"(paper: {r['reported']}) from {r['table']}")
            elif r["status"] == "differs":  # model-written code: a mismatch is the tool's, until shown otherwise
                L.append(f"- claim {r['claim']}: not reproduced by the tool — its code gave {r['quantity']} = "
                         f"{r['value']:.4g} from {r['table']}, the paper reports {r['reported']}; the code may "
                         "compute another quantity or subset, so this is not counted against the paper")
            else:  # the model's reason is not shown: it is a guess about the files, not a finding
                L.append(f"- claim {r['claim']}: not redone — the tool could not compute this claim's figure "
                         "from the data files")
    L += ["", "**Failed**", ""]
    fails = [f"- {f['what']}: {f['detail']} {f['cite']}" for f in dc["failed"]]
    fails += [f"- claim {x['claim']}: the paper reports {x['number']}, the data hold {x['how'].split('hold ')[-1]} {x['cite']}"
              for x in dc.get("conflicts", [])]
    fails += [f"- statistics: {s_['what']}"
              + (f" (claim {', '.join(map(str, s_['claims']))}: CONTRADICTED)" if s_.get("claims") else "")
              + (f" · script `{s_['script']}`" if s_.get("script") else "") + f" {s_['cite']}"
              for s_ in sts if not s_["consistent"] and s_.get("kind") not in WORDING_KINDS]

    L += fails or ["- none"]
    L += ["", "**Could not be run**", ""]
    L += [f"- {x['file']}: {x['why']}" for x in dc["could_not_run"]] or ["- nothing"]
    L += code_vs_methods_markdown(d.get("code_vs_methods"))
    g = d["reporting_gaps"]
    L += ["", "## Reporting gaps", "", "**Documented problems**", ""]
    L += [f"- {p['text']} {p['cite']}" for p in g["documented_problems"]] or ["- none found"]
    mc = g.get("methods_concerns", [])
    if mc:
        L += ["", "**Methods concerns** (questions for the authors; they do not change any verdict)", ""]
        L += [f"- {m['text']} {' '.join(m['cites'])}" for m in mc]
    L += ["", "**Missing information**", ""]
    L += [f"- {m['text']} {m['cite']}" for m in g["missing_information"]] or ["- none"]
    L += ["", "## Questions for the authors", ""]
    L += [f"{i}. {q}" for i, q in enumerate(d["questions_for_authors"], 1)] or ["(none)"]
    r = d["recommendation"]
    L += ["", "## Recommendation", "", f"**{r['decision']}** (confidence: {r['confidence']}). {r['reason']}", ""]
    cc = d.get("citation_check")
    if cc and cc.get("checked"):
        L += ["---", "", f"Citations re-opened in the source files: **{cc['confirmed']} of {cc['checked']} confirmed**"
              + (f", {cc['page_corrected']} page number(s) corrected" if cc.get("page_corrected") else "") + "."]
        for u in cc.get("unresolved", [])[:10]:
            L.append(f"- not confirmed: {u['what']} {u['cite']}")
        L.append("")
    return "\n".join(L)
