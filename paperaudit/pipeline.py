"""End-to-end: paper -> claims -> evidence -> verdicts -> report."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .claims import LLMClaimExtractor, RuleClaimExtractor
from .ingest import load
from .llm import LLM, make_llm
from .model import AuditReport, Document, Kind, Verdict
from .retrieve import Index
from .verify import LLMJudge, RuleJudge


def audit(paper: str | Path | Document, llm: LLM | str | None = "auto", model: str | None = None,
          max_claims: int = 40, workers: int = 4, embeddings: bool = False) -> AuditReport:
    doc = paper if isinstance(paper, Document) else load(paper)
    if isinstance(llm, str):
        llm = make_llm(llm, model)
    index = Index(doc)
    if embeddings:
        index.enable_embeddings()

    extract = LLMClaimExtractor(llm, max_claims) if llm else RuleClaimExtractor(max_claims)
    judge = LLMJudge(llm) if llm else RuleJudge()
    claims = extract(doc)

    if llm and workers > 1 and not llm.name.startswith("hf"):
        with ThreadPoolExecutor(workers) as ex:
            audits = list(ex.map(lambda c: judge(doc, index, c), claims))
    else:
        audits = [judge(doc, index, c) for c in claims]

    counts = Counter(a.verdict.value for a in audits)
    traced = sum(1 for a in audits if a.evidence)
    stats = {
        "sentences": len(doc.sentences),
        "pages": max((s.page for s in doc.sentences), default=0),
        "sections": doc.sections(),
        "tables_rows": sum(1 for s in doc.sentences if s.kind == Kind.TABLE),
        "captions": sum(1 for s in doc.sentences if s.kind == Kind.CAPTION),
        "references": len(doc.references),
        "claims": len(audits),
        "verdicts": {v.value: counts.get(v.value, 0) for v in Verdict},
        "traced_to_evidence": traced,
        "trace_rate": round(traced / len(audits), 3) if audits else 0.0,
        "claims_with_issues": sum(1 for a in audits if a.issues),
    }
    return AuditReport(title=doc.title, source=doc.source, backend=getattr(llm, "name", "rules"),
                       audits=audits, stats=stats)
