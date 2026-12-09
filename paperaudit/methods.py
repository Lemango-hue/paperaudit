"""Method concerns a careful reviewer raises, each anchored on numbers or words the paper itself writes.

  * groups compared at different ages   "median age 64" (patients) vs "median age 55" (controls), and no sign of age
                                         matching or adjustment anywhere in the paper
  * many P values, no correction         10 or more P values and no Bonferroni / FDR / Holm / permutation / q-value
  * cells counted as if independent      thousands of cells or nuclei from few individuals, with no individual-level
                                         model (mixed model, pseudo-bulk, random effect)

They are listed as concerns with a question for the authors; they never change a verdict.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .model import Document, Kind

_GROUPS = [("case", r"patients?|cases?|cancers?|affected|probands?"), ("control", r"controls?|healthy"),
           ("mutant", r"mutant|mutated|mutations?"), ("wild", r"wild[- ]type|non-?mutant|without (?:the )?mutation")]
_AGE = re.compile(r"\b(?:median|mean|average)\s+age(?:\s+(?:at|of)\s+(?:diagnosis|onset|enrollment|death))?"
                  r"(?:\s+(?:was|of|=|:))?\s*(?:\w+\s+){0,3}?(\d{1,3}(?:\.\d)?)\s*(?:years|yr|y\b)?", re.I)
_MATCHED = re.compile(r"age[- ]matched|matched (?:for|by|on) age|adjusted for (?:\w+ ){0,3}age|age[- ]adjusted|"
                      r"adjusting for (?:\w+ ){0,3}age|age as a covariate|stratified by age", re.I)
_CORRECTION = re.compile(r"bonferroni|false discovery|\bFDR\b|holm|benjamini|q[- ]?values?|permutation|"
                         r"multiple (?:testing|comparisons?) (?:correction|adjustment)|family-?wise", re.I)
_P = re.compile(r"\b[Pp]\s*[<=≤]\s*0?\.\d")
_CELLS = re.compile(r"\b(\d{1,3}(?:,\d{3})+|\d{4,})\s+(?:single[- ]nucle(?:us|i)\s+)?(cells|nuclei|transcriptomes)\b", re.I)
_PEOPLE = re.compile(r"\b(\d{1,3})\s+(individuals|subjects|participants|donors|patients|mice|animals)\b", re.I)
_MIXED = re.compile(r"mixed[- ]effects?|mixed models?|random effects?|pseudo-?bulk|individual[- ]level|"
                    r"per[- ]individual|aggregated (?:by|per) (?:individual|subject|donor)", re.I)


@dataclass
class Concern:
    kind: str
    text: str
    question: str
    cites: list[str]
    severity: str = "minor"


def _cite(pid: str, file: str, s) -> str:
    return f"[{pid} · {file} · p. {s.page} · {s.section} · sentence {s.id}]"


def concerns(doc: Document, pid: str, file: str) -> list[Concern]:
    out: list[Concern] = []
    text_sents = [s for s in doc.sentences if s.kind == Kind.TEXT and s.section not in ("references", "publisher page")]
    full = " ".join(s.text for s in text_sents)

    # 1) groups compared at different ages
    ages = []
    for k, s in enumerate(text_sents):
        prev = text_sents[k - 1].text if k else ""
        for m in _AGE.finditer(s.text):
            age = float(m.group(1))
            if not 1 <= age <= 110:
                continue
            # the group is named in the same sentence, or in the one before ("We studied 1005 patients ... The
            # median age at diagnosis was 64")
            window = (s.text[max(0, m.start() - 120): m.end() + 80] if re.search(
                "|".join(p for _, p in _GROUPS), s.text, re.I) else prev[-200:] + " " + s.text[: m.end() + 40]).lower()
            # the group word closest to the age figure ("healthy control cohort ... median age 55 ... history of
            # cancer" belongs to the controls)
            pos = window.find(m.group(0).lower()[:20])
            pos = pos if pos >= 0 else len(window) // 2
            best = min(((abs(mm.start() - pos), g) for g, pat in _GROUPS for mm in re.finditer(pat, window)),
                       default=None)
            if best:
                ages.append((best[1], age, s))
    pairs = {("case", "control"), ("mutant", "wild")}
    done = set()
    for g1, a1, s1 in ages:
        for g2, a2, s2 in ages:
            if (g1, g2) in pairs and abs(a1 - a2) >= 8 and (g1, g2) not in done and not _MATCHED.search(full):
                done.add((g1, g2))
                out.append(Concern("age imbalance",
                                   f"The {g1} group is {'older' if a1 > a2 else 'younger'} than the {g2} group "
                                   f"(age {a1:g} vs {a2:g}) and the paper does not say the groups were age-matched or "
                                   "the comparison adjusted for age; age may confound the difference.",
                                   f"Were the {g1} and {g2} groups compared with adjustment for age (age {a1:g} vs {a2:g})?",
                                   [_cite(pid, file, s1), _cite(pid, file, s2)], "major" if abs(a1 - a2) >= 15 else "minor"))

    # 2) many P values, no correction for multiple testing
    with_p = [s for s in doc.sentences if s.kind in (Kind.TEXT, Kind.TABLE) and _P.search(s.text)]
    n_p = sum(len(_P.findall(s.text)) for s in with_p)
    if n_p >= 10 and not _CORRECTION.search(" ".join(s.text for s in doc.sentences)):
        out.append(Concern("multiple testing",
                           f"{n_p} P values are reported and the paper names no correction for multiple testing.",
                           "Which of the reported P values remain significant after correction for multiple testing?",
                           [_cite(pid, file, s) for s in with_p[:2]]))

    # 3) cells or nuclei analysed as independent observations
    cells = [(int(m.group(1).replace(",", "")), s) for s in text_sents for m in _CELLS.finditer(s.text)]
    people = [(int(m.group(1)), s) for s in text_sents for m in _PEOPLE.finditer(s.text)]
    if cells and people:
        nc, sc = max(cells, key=lambda x: x[0])
        npl, sp = max(people, key=lambda x: x[0])
        if nc >= 10 * npl and not _MIXED.search(full):
            out.append(Concern("unit of analysis",
                               f"{nc:,} cells come from {npl} individuals; tests that treat cells as independent "
                               "observations overstate the evidence unless they model the individual.",
                               "Do the differential results hold in an individual-level analysis (pseudo-bulk or "
                               "mixed model with the individual as a random effect)?",
                               [_cite(pid, file, sc), _cite(pid, file, sp)], "major"))
    return out[:3]
