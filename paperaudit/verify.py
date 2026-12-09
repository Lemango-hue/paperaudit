"""Judge each claim against the candidate evidence and ground every quote.

The judge (LLM or rules) proposes a verdict and evidence; then a strict,
model-free grounding step keeps only quotes that really occur in the cited
sentence. A "supported" verdict with no surviving evidence is downgraded.
That step is what makes the trace trustworthy: the system cannot cite
something the paper does not say.
"""

from __future__ import annotations

import difflib
import re

from .ingest import figure_refs, label_of
from .llm import LLM, warn
from .model import Claim, ClaimAudit, ClaimType, Document, Evidence, Kind, Sentence, Verdict
from .retrieve import PRIMARY_SECTIONS, SUMMARY_SECTIONS, Index, numbers, tokens

_OBSERVATIONAL = re.compile(r"\b(observational|cross-sectional|retrospective|correlational|cohort|survey|"
                            r"case-control|association)\b", re.I)
_CAUSAL_WORDS = re.compile(r"\b(causes?|caused|leads? to|led to|results? in|drives?|induces?|prevents?|"
                           r"because of|effect of)\b", re.I)
# a laboratory manipulation: the investigators set the cause themselves, so causal wording describes an experiment
_EXPERIMENT_WORDS = re.compile(r"\b(pre-?treat\w*|incubat\w*|in vitro|assays?|treated with|knock-?outs?|knocked out|"
                               r"transfect\w*|immunoprecipitat\w*|administered|administration of)\b", re.I)
_STRONG_WORDS = re.compile(r"\b(prove[sd]?(?! (?:to be|useful|effective|particularly|valuable|helpful|difficult|"
                           r"challenging))|proof|definitive(?:ly)?|always|never|all patients|"
                           r"guarantee[sd]?|conclusively|undoubtedly)\b", re.I)


def norm(t: str) -> str:
    t = t.lower().replace("−", "-").replace("–", "-").replace("—", "-")
    return re.sub(r"[^a-z0-9.%<>=-]+", " ", t).strip()


def ground_quote(quote: str, sent: Sentence) -> str | None:
    """Return the verbatim span of `sent` matching `quote`, or None if it is not really there."""
    if not quote:
        return sent.text if len(sent.text) < 400 else None
    nq, ns = norm(quote), norm(sent.text)
    if nq and nq in ns:
        # map back to the original text: take the best-matching window of the same length
        return _best_window(quote, sent.text)
    ratio = difflib.SequenceMatcher(None, nq, ns).find_longest_match(0, len(nq), 0, len(ns)).size / max(1, len(nq))
    if ratio >= 0.85:
        return _best_window(quote, sent.text)
    return None


def _best_window(quote: str, text: str) -> str:
    words = text.split()
    n = max(1, len(quote.split()))
    best, best_r = text, 0.0
    for i in range(0, max(1, len(words) - n + 1)):
        w = " ".join(words[i:i + n])
        r = difflib.SequenceMatcher(None, norm(quote), norm(w)).ratio()
        if r > best_r:
            best, best_r = w, r
    return best if best_r > 0.6 else text


def candidate_pool(doc: Document, index: Index, claim: Claim, k: int) -> list[Sentence]:
    hits = [s for s, _ in index.search(claim, k=k)]
    pool = list(hits)
    # statistics often sit in the sentence right before/after the best hits: add those neighbours
    pos = {u.id: i for i, u in enumerate(index.units)}
    for s in hits[:4]:
        i = pos.get(s.id)
        for j in (i - 1, i + 1) if i is not None else ():
            if 0 <= j < len(index.units):
                u = index.units[j]
                if u not in pool and u.id not in claim.source_ids and u.section not in SUMMARY_SECTIONS:
                    pool.append(u)
    # follow internal cross-references ("Table 2", "Fig. 3") to the caption and the table rows
    refs = figure_refs(claim.text)
    for sid in claim.source_ids:
        if doc.get(sid):
            refs |= figure_refs(doc.get(sid).text)
    if refs:
        for s in index.units:
            if s.kind in (Kind.CAPTION, Kind.TABLE) and label_of(s.text) in refs and s not in pool:
                pool.append(s)
                if len(pool) > k + 12:
                    break
    # the sentence right after the claim often holds its statistics
    for sid in claim.source_ids:
        s = doc.get(sid)
        if not s:
            continue
        body = index.units
        pos = next((i for i, u in enumerate(body) if u.id == sid), None)
        if pos is not None and pos + 1 < len(body) and body[pos + 1] not in pool:
            pool.append(body[pos + 1])
    return pool


# numbers that are part of a name, not a result: "type 2", "grade 4", "COVID-19", "IL-6", "19q13.2".
# ("APOE4", "IDH1", "R132", "ε4": a number glued after a letter is already not read as a number.)
# Only whole integers are masked: decimals and percentages stay checked.
_NAME_NUMBERS = re.compile(
    r"\b(?:type|grade|stage|class|phase|chromosome|exon|codon)\s+\d+(?![.,]\d|\d|\s?%)"   # type 2, grade 4
    r"|(?<=[^\W\d_])-\d+(?![.,]\d|\d|\s?%)"                                              # COVID-19, IL-6
    r"|(?<![\w.])\d+[A-Za-z]\d[\w.]*",                                                    # 19q13.2, 4p16.3
    re.I)


def missing_numbers(doc: Document, claim: Claim, evidence: list[Evidence]) -> list[str]:
    """Key figures of the claim (not p-values, not parts of names) that no backing passage contains."""
    cn = {n for n in numbers(_NAME_NUMBERS.sub(" ", claim.text)) if not (float(n) < 0.06 and "." in n)}
    if not cn or not evidence:
        return sorted(cn) if cn else []
    en = set().union(*(numbers(doc.get(e.sentence_id).text) for e in evidence if doc.get(e.sentence_id)))
    return sorted(cn - en)


def heuristic_issues(doc: Document, claim: Claim, evidence: list[Evidence]) -> list[str]:
    issues = []
    # check the paper's own wording too: a rewritten claim may have lost "always" or "causes"
    wording = " ".join([claim.text] + [doc.get(i).text for i in claim.source_ids if doc.get(i)])
    methods_text = " ".join(s.text for s in doc.sentences if s.section == "methods")
    if _CAUSAL_WORDS.search(wording) and _OBSERVATIONAL.search(methods_text) and not re.search(
            r"\brandomi[sz]ed\b", methods_text, re.I) and not _EXPERIMENT_WORDS.search(wording):
        issues.append("Causal wording, but the methods describe an observational/correlational design.")
    if _STRONG_WORDS.search(wording):
        issues.append("Absolute wording (e.g. 'proves', 'always') that a single study rarely supports.")
    if evidence:
        missing = missing_numbers(doc, claim, evidence)
        if missing:
            issues.append("Numbers not found in the cited evidence: " + ", ".join(missing))
    return issues


def primary_evidence(doc: Document, claim: Claim) -> list[Evidence]:
    """A claim stated in the Results (or in a table) is itself the report of the data."""
    out = []
    for sid in claim.source_ids:
        s = doc.get(sid)
        if s and (s.section in PRIMARY_SECTIONS or s.kind in (Kind.TABLE, Kind.CAPTION)):
            out.append(Evidence(s.id, s.text, "reports", s.page, s.kind.value))
    return out


_BACKING = ("supports", "reports")


# --------------------------------------------------------------------- rules

class RuleJudge:
    name = "rules"

    def __call__(self, doc: Document, index: Index, claim: Claim) -> ClaimAudit:
        hits = index.search(claim, k=6)
        cn = numbers(claim.text)
        ct = set(tokens(claim.text))
        evidence: list[Evidence] = primary_evidence(doc, claim)
        best_cov = 1.0 if evidence else 0.0
        clash = None
        for s, score in hits[:4]:
            st = set(tokens(s.text))
            cov = len(ct & st) / max(1, len(ct))
            sn = numbers(s.text)
            num_hit = bool(cn & sn)
            if cn and sn and not num_hit and cov >= 0.35 and clash is None:
                clash = s  # same topic, different figures
            if cov >= 0.3 or num_hit:
                evidence.append(Evidence(s.id, s.text, "supports", s.page, s.kind.value))
                best_cov = max(best_cov, cov + (0.4 if num_hit else 0))
        found_nums = set().union(*(numbers(doc.get(e.sentence_id).text) for e in evidence)) if evidence else set()
        cites = _cited_refs(doc, claim)
        primary = any(e.role == "reports" for e in evidence)
        # the figures of a claim must come from passages on the same topic, not from anywhere
        key_nums = {n for n in cn if not (float(n) < 0.06 and "." in n)}  # p-values are too generic
        topical = [doc.get(e.sentence_id).text for e in evidence
                   if len(ct & set(tokens(doc.get(e.sentence_id).text))) / max(1, len(ct)) >= 0.25]
        together = bool(key_nums) and key_nums <= set().union(*(numbers(t) for t in topical)) if topical else False
        if cites and not primary:
            verdict, conf = Verdict.EXTERNAL, 0.6
            evidence = []
        elif cn and evidence and (together or primary):
            verdict, conf = Verdict.SUPPORTED, min(0.9, 0.55 + best_cov / 2)
        elif cn and clash is not None and not (cn & found_nums):
            evidence = [Evidence(clash.id, clash.text, "contradicts", clash.page, clash.kind.value)]
            verdict, conf = Verdict.CONTRADICTED, 0.4
        elif not cn and evidence and best_cov >= 0.6:
            verdict, conf = Verdict.SUPPORTED, 0.55
        elif evidence:
            verdict, conf = Verdict.PARTIAL, 0.45
        elif cites:
            verdict, conf = Verdict.EXTERNAL, 0.5
        else:
            verdict, conf = Verdict.UNSUPPORTED, 0.5
        rationale = {
            Verdict.SUPPORTED: "Key terms and figures of the claim reappear in the cited passages.",
            Verdict.PARTIAL: "Related passages found, but they do not cover every part of the claim.",
            Verdict.CONTRADICTED: "A passage on the same topic reports different figures.",
            Verdict.EXTERNAL: "Only backed by a citation to other work; no evidence inside this paper.",
            Verdict.UNSUPPORTED: "No passage in the paper backs this claim.",
        }[verdict]
        return ClaimAudit(claim, verdict, round(conf, 2), evidence, rationale, cites,
                          heuristic_issues(doc, claim, evidence))


def _cited_refs(doc: Document, claim: Claim):
    out = []
    for sid in claim.source_ids:
        s = doc.get(sid)
        for rid in (s.citations if s else []):
            r = doc.ref(rid)
            if r and r not in out:
                out.append(r)
    return out


# --------------------------------------------------------------------- LLM

JUDGE_SYSTEM = """You are a rigorous scientific reviewer checking whether a paper's own content backs a claim.

You get one CLAIM and numbered PASSAGES from the same paper (text, table rows, figure/table captions). Decide:
- "supported": the passages directly establish the claim (numbers, direction and conditions match).
- "partially_supported": the passages back part of it, or the claim overstates them (stronger wording, broader population, causal language from correlational data, missing condition).
- "contradicted": a passage states something incompatible (different number or opposite direction). In particular, when a passage gives a DIFFERENT value for the same quantity the claim states (the claim says 27 risk alleles, the results 18; the abstract says 6.95%, the table 11.58% for the same figure), the verdict is "contradicted", even if everything else matches and even if one of the two might be a typo: name both values in "issues". Never answer "supported" while your issues say a number of the claim differs from the paper. It must be truly the SAME quantity: designed vs. used, before vs. after filtering, a subgroup vs. the whole sample, one model vs. another are different quantities, not a contradiction; and a value that rounds to the claim's (4.1% for "at most 4%") is not a different value. If there is a plausible reading under which both numbers are right (one count excludes a sample the paper drops elsewhere, a subgroup, another time point), it is not a contradiction: answer "partially_supported" and say so in issues.
- "unsupported": nothing in the passages establishes it.
- "cited_external": the paper only backs it by citing other work.

The claim's own sentence in the abstract, introduction or conclusion is NOT evidence: a paper repeating itself proves nothing. Evidence must come from the PASSAGES list (methods, results, tables, figures, discussion), cited by their [id]. A passage marked "the claim's own sentence: it REPORTS the data" is the data itself and counts.
Planned, proposed or hypothetical procedures ("we will measure", "the framework can be used to"), reporting checklists and descriptions of what a method is designed to do are NOT evidence that a result was obtained.
Judge the claim on what the passages establish: if they do not establish it, answer "unsupported" even if the claim sounds plausible.

Only use the passages given. Quote evidence VERBATIM from the passage (an exact substring, as short as possible but complete). Never paraphrase in "quote".

Answer with JSON only:
{"verdict": "...", "confidence": 0.0-1.0,
 "evidence": [{"id": "p4.s2", "quote": "exact substring", "role": "supports|contradicts|context"}],
 "rationale": "one or two sentences",
 "issues": ["short description of any overstatement, number mismatch, missing statistics, etc."]}"""


SECOND_NOTE = """

You are the second reviewer of this claim. Judge it yourself from the passages; the first reviewer's view is given
only so you can check it. "partially_supported" is right only when a specific part of the claim (a number, a group, a
condition, a causal or general wording) is not established by the passages: name that part in "issues". Different
wording with the same meaning is not an overstatement. If the passages establish every part, answer "supported"."""


class LLMJudge:
    def __init__(self, llm: LLM, k: int = 16):
        self.llm, self.k = llm, k
        self.name = llm.name

    def __call__(self, doc: Document, index: Index, claim: Claim) -> ClaimAudit:
        pool = candidate_pool(doc, index, claim, self.k)
        cites = _cited_refs(doc, claim)
        stated = "; ".join(f"({doc.get(sid).section}) {doc.get(sid).text}"
                           for sid in claim.source_ids if doc.get(sid))
        refs = "; ".join(f"[{r.label}] {r.text[:160]}" for r in cites)
        primary = primary_evidence(doc, claim)
        lines = [f"[{e.sentence_id}] (results, the claim's own sentence: it REPORTS the data) {e.quote}"
                 for e in primary]
        lines += [f"[{s.id}] ({s.section}, {s.kind.value}, page {s.page}) {s.text}" for s in pool]
        passages = "\n".join(lines)
        user = (f"CLAIM ({claim.type.value}): {claim.text}\n\nWhere the paper states it: {stated or 'n/a'}\n"
                f"Works it cites there: {refs or 'none'}\n\nPASSAGES:\n{passages or '(none found)'}")
        try:
            out = self.llm.complete_json(JUDGE_SYSTEM, user, max_tokens=4000)
            referee = getattr(self.llm, "referee", None)
            first = str(out.get("verdict", "")).lower() if isinstance(out, dict) else ""
            # a claim the main model found backed only in part, or not at all, while passages were found: a stronger
            # model judges it again, told what the first one said, so that "in part" names the part that is missing
            second = getattr(self.llm, "second", None)
            if second is not None and first in ("partially_supported", "unsupported") and pool:
                prior = "; ".join(str(i) for i in (out.get("issues") or [])[:4])
                try:
                    alt = second.complete_json(JUDGE_SYSTEM + SECOND_NOTE,
                                               user + f"\n\nA FIRST REVIEWER said \"{first}\": "
                                               f"{prior or 'no reason given'}", max_tokens=4000)
                    if isinstance(alt, dict) and alt.get("verdict"):
                        out = alt
                except Exception as e:
                    warn(f"second opinion failed on {claim.id}: {type(e).__name__}; keeping the first verdict")
            # any "contradicted" (the main model's or the second opinion's) is checked by the referee model before it
            # counts: a false accusation costs more than the extra call (a few claims per paper go to it)
            now = str(out.get("verdict", "")).lower() if isinstance(out, dict) else ""
            if referee is not None and now == "contradicted":
                try:
                    ref = referee.complete_json(JUDGE_SYSTEM, user, max_tokens=4000)
                    if isinstance(ref, dict) and ref.get("verdict"):
                        out = ref
                except Exception as e:
                    warn(f"referee failed on {claim.id}: {type(e).__name__}; keeping the first verdict")
        except Exception as e:  # model failure: fall back to rules for this claim
            warn(f"judge failed on {claim.id}: {e}")
            a = RuleJudge()(doc, index, claim)
            a.issues.append(f"LLM judge failed ({type(e).__name__}); rule-based verdict.")
            return a
        if not isinstance(out, dict):
            out = {}
        try:
            verdict = Verdict(str(out.get("verdict", "unsupported")).lower())
        except ValueError:
            verdict = Verdict.UNSUPPORTED
        pool_ids = {s.id for s in pool}
        evidence: list[Evidence] = primary_evidence(doc, claim)
        dropped = 0
        for ev in out.get("evidence", []) or []:
            if not isinstance(ev, dict):
                continue
            sid = ev.get("id", "")
            s = doc.get(sid)
            if sid in claim.source_ids:
                continue  # already present as primary evidence, or not evidence at all
            if not s or sid not in pool_ids:
                dropped += 1
                continue
            q = ground_quote(str(ev.get("quote", "")), s)
            if q is None:
                # paraphrased quote of a real, on-topic passage: keep the passage's own words instead
                qt, st, ct = (set(tokens(str(ev.get("quote", "")))), set(tokens(s.text)), set(tokens(claim.text)))
                if qt and len(qt & st) / len(qt) >= 0.5 and len(ct & st) / max(1, len(ct)) >= 0.2 \
                        and len(s.text) <= 600:
                    q = s.text
                else:
                    dropped += 1
                    continue
            role = ev.get("role", "supports")
            evidence.append(Evidence(sid, q, role if role in ("supports", "contradicts", "context") else "supports",
                                     s.page, s.kind.value))
        issues = [str(i) for i in out.get("issues", []) or [] if i]
        if dropped:
            issues.append(f"{dropped} quote(s) proposed by the model were not found verbatim and were discarded.")
        if verdict in (Verdict.SUPPORTED, Verdict.PARTIAL) and not any(e.role in _BACKING for e in evidence):
            # the judge backed the claim but labelled its verified body quotes "context": take them as support
            for e in evidence:
                if e.role == "context":
                    e.role = "supports"
        supporting = [e for e in evidence if e.role in _BACKING]
        rationale = str(out.get("rationale", "")).strip()
        model_verdict = verdict
        if verdict in (Verdict.SUPPORTED, Verdict.PARTIAL) and not supporting:
            verdict = Verdict.EXTERNAL if cites else Verdict.UNSUPPORTED
        if verdict == Verdict.CONTRADICTED and not any(e.role == "contradicts" for e in evidence):
            verdict = Verdict.UNSUPPORTED
        if verdict != model_verdict:
            issues.append(f"Downgraded from '{model_verdict.value}': no quote from the body of the paper "
                          "could be verified.")
            rationale = (f"The judge said '{model_verdict.value}', but none of its evidence could be verified "
                         f"in the body of the paper. Judge's reasoning: {rationale}")
        for extra in heuristic_issues(doc, claim, supporting):
            if extra not in issues:
                issues.append(extra)
        # a claim whose key figures appear in no backing passage is not fully supported
        if verdict == Verdict.SUPPORTED and not any(e.role == "reports" for e in supporting)                 and missing_numbers(doc, claim, supporting):
            verdict = Verdict.PARTIAL
            rationale = ("Key figures of the claim were not found in the backing passages. " + rationale).strip()
        try:
            conf = float(out.get("confidence", 0.5))
        except (TypeError, ValueError):
            conf = 0.5
        if verdict != model_verdict:
            conf = min(conf, 0.5)
        return ClaimAudit(claim, verdict, round(max(0.0, min(1.0, conf)), 2), evidence,
                          rationale, cites, issues)
