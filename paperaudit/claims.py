"""Extract the claims ("findings") a paper makes.

Two extractors with the same output:
  * LLMClaimExtractor: reads the claim-bearing sections sentence by sentence
    (every sentence carries its id) and returns atomic claims with the ids of
    the sentences that state them.
  * RuleClaimExtractor: cue-word heuristics; used when no model is available
    and as a safety net.
"""

from __future__ import annotations

import re

from .llm import LLM, warn
from .model import Claim, ClaimType, Document, Kind, Sentence
from .retrieve import numbers, tokens

CLAIM_SECTIONS = ("abstract", "results", "discussion", "conclusion", "front matter", "body")

_CUES = re.compile(
    r"\b(we (?:show|find|found|demonstrate|observe[d]?|report|conclude|confirm|establish|identify|identified)|"
    r"(?:results?|data|findings|analys[ie]s) (?:show|shows|showed|suggest|indicate|reveal|demonstrate)|"
    r"significant(?:ly)?|associated with|correlat|outperform|improv|increas|decreas|reduc|higher|lower|"
    r"(?:leads?|led) to|caus|predict|effective|superior|inferior|no (?:significant )?difference|"
    r"prove|caus|always|never|conclusive|p\s*[<=>]\s*0?\.\d+|\d+(?:\.\d+)?\s?%|odds ratio|hazard ratio|confidence interval|accuracy|f1)",
    re.I,
)
_HEDGE_OR_AIM = re.compile(
    r"\b(we aim|this study aims|the aim|aims? (?:of|to)|objective|we hypothesi[sz]e|in this paper,? we|future work|"
    r"future (?:research|studies|work)|further (?:research|studies|work) (?:is|are) (?:needed|required|warranted)|"
    r"(?:is|are|was|were|remains?) (?:unclear|unknown|poorly understood|not well understood)|little is known|"
    r"few studies|can inform|could inform|may inform)\b", re.I)
# absolute wording turns even a "future work" sentence into a checkable (and suspicious) assertion
_ABSOLUTE = re.compile(r"\b(always|never|prove[sn]?|proved|conclusive(?:ly)?|definitive(?:ly)?|undoubtedly|certainly)\b",
                       re.I)


# acknowledgments and funding lines that sit under a "Conclusion" heading when the paper has no own heading for them
_THANKS = re.compile(r"\b(we (?:thank|acknowledge|are grateful)|(?:was|were|is) (?:supported|funded) by|"
                     r"supported this (?:work|project|research)|grant (?:no|number)|under contract|"
                     r"reprint requests|correspondence (?:to|should)|to whom correspondence|"
                     r"(?:^|\. )from the (?:\w+ )*(?:division|department|institute)|"
                     r"(?:we )?test(?:ed|s)? the hypothesis)\b", re.I)


# a figure legend that says how a panel was made ("CSF ApoE was visualized by immunoblot (Lower)"): a procedure, not
# a finding
_PROCEDURE = re.compile(r"\((?:Upper|Lower|Left|Right|Top|Bottom|Inset)\)|\b(?:was|were) (?:visuali[sz]ed|stained|"
                        r"photographed|imaged|immunoblotted)\b", re.I)


# a reviewer's remark written as a claim: "The abstract reports X as 6.95%, whereas the results report 11.58%"
_META_CLAIM = re.compile(r"\b(?:the )?(?:abstract|paper|results?|authors?|text|table)\s+(?:reports?|states?|gives?|says?)\b"
                         r".{0,200}\b(?:whereas|while|but|than)\b.{0,200}\b(?:reports?|states?|gives?|says?)\b|"
                         r"\b(?:abstract|summary)\b.{0,160}\b(?:results?|table|main text)\b.{0,80}"
                         r"\b(?:differ\w*|conflict\w*|inconsisten\w*|does not match)\b|\btypo\b", re.I)


# what a paper says but does not establish itself: background ("it is well known", "is increasingly popular"),
# recommendations and calls to act. Not findings to check (the expert assessment judges the conclusions)
_CONTEXT = re.compile(
    r"\b(it is (?:well[- ])?(?:known|established|accepted|recognized)|(?:is|are) (?:well[- ])?(?:known|established) "
    r"(?:that|to)|widely (?:quoted|used|accepted|believed|recognized|known)|increasingly (?:popular|used|common|"
    r"recognized|important)|has (?:long )?been (?:shown|suggested|proposed|reported) (?:that|to)|previous (?:studies|"
    r"work|research) (?:have|has)|(?:is|are) (?:strongly )?recommended|we recommend|should (?:not )?(?:be|consider|aim|focus|"
    r"include|prioriti[sz]e|target)|(?:need|needs) to be|must be (?:considered|addressed|taken)|"
    r"(?:is|are) (?:needed|warranted|required) to)\b", re.I)
_OWN = re.compile(r"\b(we|our|here|this (?:study|paper|work|analysis|trial|cohort))\b", re.I)


_BACKGROUND = re.compile(r"\b(it is (?:well[- ])?(?:known|established|accepted|recognized)|widely (?:quoted|accepted|"
                         r"believed|recognized|known)|previous (?:studies|work|research) (?:have|has))\b", re.I)


def _context_only(text: str) -> bool:
    """Background or a recommendation, not in the authors' voice: a figure of its own keeps a recommendation in
    (it may be checkable), never common knowledge ("it is well known that ... 70%")."""
    if _OWN.search(text) or _ABSOLUTE.search(text):
        return False
    return bool(_BACKGROUND.search(text)) or (bool(_CONTEXT.search(text)) and not re.search(r"\d", text))


def _truncated(text: str) -> bool:
    """A sentence cut at a page or column break ("... higher probabilities for elimination at the")."""
    t = text.rstrip()
    return len(t) > 20 and not re.search(r"[.!?)\]\"”’%]$|\d$", t)


def _not_a_finding(text: str) -> bool:
    return (bool(_THANKS.search(text)) or bool(_PROCEDURE.search(text)) or _context_only(text)
            or (bool(_HEDGE_OR_AIM.search(text)) and not _ABSOLUTE.search(text)))


def classify(text: str) -> ClaimType:
    t = text.lower()
    if re.search(r"\b(outperform|better than|worse than|compared (?:to|with)|than|versus|vs\.?|superior|inferior)\b", t):
        return ClaimType.COMPARISON
    if re.search(r"\b(caus|leads? to|led to|results? in|drives?|induc|due to|because)\w*", t):
        return ClaimType.CAUSAL
    if re.search(r"\d|significant|increas|decreas|reduc|associated|correlat|accuracy|rate", t):
        return ClaimType.RESULT
    if re.search(r"\b(we (?:used|collected|recruited|trained|measured|performed|conducted)|were (?:recruited|collected|measured))\b", t):
        return ClaimType.METHOD
    if re.search(r"\b(suggest|indicat|impl|may|might|could|likely)\w*", t):
        return ClaimType.INTERPRETATION
    return ClaimType.RESULT


def _dedupe(claims: list[Claim], thr: float = 0.8) -> list[Claim]:
    kept: list[Claim] = []
    sigs: list[set[str]] = []
    for c in claims:
        sig = set(tokens(c.text))
        dup = next((k for k, s in zip(kept, sigs) if len(sig & s) / max(1, len(sig | s)) >= thr), None)
        if dup is not None:
            # same statement made twice (abstract and conclusion): audit once, from both places
            dup.source_ids += [i for i in c.source_ids if i not in dup.source_ids]
            continue
        kept.append(c)
        sigs.append(sig)
    for i, c in enumerate(kept, start=1):
        c.id = f"C{i}"
    return kept


def _cap(claims: list[Claim], summary_ids: set[str], max_claims: int) -> list[Claim]:
    """Every headline claim (abstract / conclusion) is kept; the cap only trims the others."""
    head = [c for c in claims if set(c.source_ids) & summary_ids]
    rest = [c for c in claims if not set(c.source_ids) & summary_ids]
    out = head + rest[: max(0, max_claims - len(head))]
    for i, c in enumerate(out, start=1):
        c.id = f"C{i}"
    return out


class RuleClaimExtractor:
    def __init__(self, max_claims: int = 40, dedupe: bool = True):
        self.max_claims, self.dedupe = max_claims, dedupe

    def __call__(self, doc: Document) -> list[Claim]:
        out = []
        has_abstract = any(s.section == "abstract" for s in doc.sentences)
        for s in doc.sentences:
            if s.kind != Kind.TEXT or s.section not in CLAIM_SECTIONS:
                continue
            if s.section == "front matter" and has_abstract:
                continue  # title, authors, affiliations
            if len(s.text) < 40 or _not_a_finding(s.text) or _truncated(s.text):
                continue
            if re.match(r"(?:and|or|but|whereas|while|which|that|with|whose)\b", s.text):
                continue  # the second half of a sentence cut at a page or column break: not a claim on its own
            has_figure = s.section in ("abstract", "conclusion") and any(
                float(n) >= 10 or "." in n for n in numbers(s.text)) \
                and not re.search(r"\bdoi\b|10\.\d{4,}/|https?://|copyright|©|citation:", s.text, re.I)
            if not (_CUES.search(s.text) or has_figure):
                continue
            out.append(Claim(id="", text=s.text, type=classify(s.text), source_ids=[s.id], section=s.section))
        # headline findings first: abstract and conclusion, then the rest in reading order
        out.sort(key=lambda c: 0 if c.section in ("abstract", "conclusion") else 1)
        summary_ids = {s.id for s in doc.sentences if s.section in ("abstract", "conclusion")}
        return _cap(_dedupe(out) if self.dedupe else out, summary_ids, self.max_claims)


CLAIM_SYSTEM = """You are a meticulous scientific reviewer. You extract the claims a paper makes so that each one can later be checked against the paper's own evidence.

Rules:
- A claim is an atomic, checkable statement the AUTHORS assert as a finding or conclusion of THIS paper (results, comparisons, causal statements, interpretations). Split compound sentences into separate claims.
- Keep numbers, units, effect sizes, p-values and conditions exactly as written, and keep EVERY number the source sentence gives (a duration, a count, a baseline value): never drop one when you merge or rewrite.
- Write what the paper claims, never a remark about the paper: no claim may say that the abstract and the results differ, that a value is inconsistent, or what "the paper reports" — checking that is the reviewer's job, not a claim. If you notice such a mismatch, still write the paper's own statement with its own number.
- Do not include background facts attributed to other work or to common knowledge ("it is well known", "is increasingly popular"), aims, hypotheses, future work, recommendations or calls to act ("X should be", "is recommended"), nor plain descriptions of what was done with no outcome (a method or a sample description is not a finding).
- Each claim must be complete: never stop a claim mid-sentence; if a sentence is cut by a page break, join it with its continuation.
- Rewrite each claim as a self-contained sentence (resolve "it", "this method" etc.), but do not add information.
- source_ids: the ids of the sentence(s) where the paper states the claim. Use only ids shown in the input.
- type: one of result, comparison, causal, method, interpretation.

Answer with JSON only: {"claims": [{"text": "...", "type": "...", "source_ids": ["p1.s3"]}]}"""


class LLMClaimExtractor:
    def __init__(self, llm: LLM, max_claims: int = 40, chunk: int = 70):
        self.llm, self.max_claims, self.chunk = llm, max_claims, chunk

    def __call__(self, doc: Document) -> list[Claim]:
        sents = [s for s in doc.sentences if s.kind in (Kind.TEXT, Kind.CAPTION) and s.section in CLAIM_SECTIONS]
        if not sents:  # unknown layout: fall back to the whole body
            sents = [s for s in doc.body() if s.kind == Kind.TEXT]
        valid = {s.id for s in doc.sentences}
        claims: list[Claim] = []
        for i in range(0, len(sents), self.chunk):
            part = sents[i:i + self.chunk]
            user = f"Paper title: {doc.title}\n\nSentences:\n" + _render(part)
            try:
                items = self.llm.complete_json(CLAIM_SYSTEM, user, max_tokens=8000)
            except Exception as e:
                warn(f"claim extraction failed on chunk {i // self.chunk + 1}: {e}")
                items = []
            if isinstance(items, dict):
                items = items.get("claims", [])
            for it in items if isinstance(items, list) else []:
                if not isinstance(it, dict) or not it.get("text"):
                    continue
                ids = [x for x in it.get("source_ids", []) if x in valid]
                sec = doc.get(ids[0]).section if ids else ""
                try:
                    ctype = ClaimType(str(it.get("type", "result")).lower())
                except ValueError:
                    ctype = classify(it["text"])
                if _not_a_finding(it["text"]) or _META_CLAIM.search(it["text"]) or _truncated(it["text"]):
                    continue  # aims, knowledge gaps, future work and remarks about the paper are not findings
                claims.append(Claim(id="", text=it["text"].strip(), type=ctype, source_ids=ids, section=sec))
        if not claims:
            warn("LLM returned no claims; using rule-based extraction")
            return RuleClaimExtractor(self.max_claims)(doc)
        # coverage guarantee: every assertive sentence of the abstract/conclusion gets audited,
        # even when the model skipped it (those are the paper's headline findings)
        # a sentence is covered only when the claims made from it keep every figure it gives: a model that merges
        # two sentences and drops "during 28 years" must not leave that figure unchecked
        said: dict[str, set[str]] = {}
        for c in claims:
            for sid in c.source_ids:
                said.setdefault(sid, set()).update(numbers(c.text))
        covered = {sid for sid, ns in said.items() if doc.get(sid) is None or not (numbers(doc.get(sid).text) - ns)}
        # one rule claim per sentence (no merging), so a covered look-alike cannot hide an uncovered sentence
        # the abstract's opening line is context ("Earlier detection is key to ...") unless it carries a
        # figure or speaks for the authors
        first_abs = next((s for s in doc.sentences if s.section == "abstract" and s.kind == Kind.TEXT), None)
        opener = first_abs.id if first_abs and not re.search(r"\d|\b(we|our|here|this (?:study|paper|work))\b",
                                                             first_abs.text, re.I) else None
        summary = [c for c in RuleClaimExtractor(10_000, dedupe=False)(doc)
                   if c.section in ("abstract", "conclusion") and not set(c.source_ids) & covered
                   and c.source_ids != [opener]]
        summary_ids = {sid for s in doc.sentences if s.section in ("abstract", "conclusion") for sid in [s.id]}
        order = {s.id: i for i, s in enumerate(doc.sentences)}

        def first_pos(c: Claim) -> int:
            return min((order.get(i, 10**9) for i in c.source_ids), default=10**9)

        head = sorted([c for c in claims if set(c.source_ids) & summary_ids] + summary, key=first_pos)
        rest = [c for c in claims if not set(c.source_ids) & summary_ids]
        return _cap(_dedupe(head + rest), summary_ids, self.max_claims)


def _render(sents: list[Sentence]) -> str:
    return "\n".join(f"[{s.id}] ({s.section}{', ' + s.kind.value if s.kind != Kind.TEXT else ''}) {s.text}"
                     for s in sents)
