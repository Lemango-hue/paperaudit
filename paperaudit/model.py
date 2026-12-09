"""Data model shared by every stage of the pipeline.

Every piece of text the system talks about has a stable id ("p3.s12" = page 3,
sentence 12) so any claim, verdict or quote can be traced back to the exact
place in the paper.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional


class Kind(str, Enum):
    TEXT = "text"
    CAPTION = "caption"        # "Figure 2. ..." / "Table 1. ..."
    TABLE = "table"            # a row of a table, flattened
    HEADING = "heading"
    REFERENCE = "reference"    # an entry of the bibliography
    FRAGMENT = "fragment"      # equations, figure-internal labels, broken text: never evidence


@dataclass
class Sentence:
    id: str
    text: str
    page: int
    section: str
    kind: Kind = Kind.TEXT
    citations: list[str] = field(default_factory=list)  # reference ids cited here, e.g. ["ref12"]
    bbox: Optional[tuple[float, float, float, float]] = None


@dataclass
class Reference:
    id: str          # "ref12"
    label: str       # "12" or "Smith et al., 2020"
    text: str


@dataclass
class Document:
    title: str
    source: str
    sentences: list[Sentence]
    references: list[Reference] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._by_id = {s.id: s for s in self.sentences}
        self._ref_by_id = {r.id: r for r in self.references}

    def get(self, sid: str) -> Optional[Sentence]:
        return self._by_id.get(sid)

    def ref(self, rid: str) -> Optional[Reference]:
        return self._ref_by_id.get(rid)

    def sections(self) -> list[str]:
        seen: list[str] = []
        for s in self.sentences:
            if s.section not in seen:
                seen.append(s.section)
        return seen

    def body(self) -> list[Sentence]:
        """Sentences that can serve as evidence (no headings, no bibliography)."""
        return [s for s in self.sentences if s.kind not in (Kind.HEADING, Kind.REFERENCE, Kind.FRAGMENT)]


class ClaimType(str, Enum):
    RESULT = "result"            # quantitative / empirical finding
    COMPARISON = "comparison"    # X outperforms / differs from Y
    CAUSAL = "causal"            # X causes / leads to Y
    METHOD = "method"            # what was done
    INTERPRETATION = "interpretation"  # conclusion / implication drawn
    BACKGROUND = "background"    # prior knowledge, usually cited


class Verdict(str, Enum):
    SUPPORTED = "supported"
    PARTIAL = "partially_supported"
    UNSUPPORTED = "unsupported"
    CONTRADICTED = "contradicted"
    EXTERNAL = "cited_external"  # backed only by a citation to another work


@dataclass
class Claim:
    id: str
    text: str
    type: ClaimType
    source_ids: list[str]        # where the paper states the claim
    section: str = ""


@dataclass
class Evidence:
    sentence_id: str
    quote: str                   # verbatim text from the paper
    role: str = "supports"       # supports | contradicts | context
    page: int = 0
    kind: str = "text"


@dataclass
class ClaimAudit:
    claim: Claim
    verdict: Verdict
    confidence: float
    evidence: list[Evidence]
    rationale: str
    citations: list[Reference] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)


@dataclass
class AuditReport:
    title: str
    source: str
    backend: str
    audits: list[ClaimAudit]
    stats: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        return _plain(d)


def _plain(x):
    if isinstance(x, Enum):
        return x.value
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    return x
