"""Command line:  python -m paperaudit paper.pdf [--llm anthropic|openai|hf|none] [--model ...] [--out dir]"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .pipeline import audit
from .report import write_html, write_json


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="paperaudit", description=__doc__)
    ap.add_argument("papers", nargs="+", help="PDF, Markdown or text files")
    ap.add_argument("--llm", default="auto", help="auto | anthropic | openai | hf | none")
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default="out")
    ap.add_argument("--max-claims", type=int, default=40)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--embeddings", action="store_true", help="re-rank evidence with sentence-transformers")
    a = ap.parse_args(argv)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for p in a.papers:
        t0 = time.time()
        rep = audit(p, llm=a.llm, model=a.model, max_claims=a.max_claims, workers=a.workers,
                    embeddings=a.embeddings)
        stem = Path(p).stem
        write_json(rep, out / f"{stem}.audit.json")
        write_html(rep, out / f"{stem}.audit.html")
        s = rep.stats
        print(f"{p}: {s['claims']} claims, {s['trace_rate']:.0%} traced, verdicts {s['verdicts']} "
              f"[{rep.backend}, {time.time() - t0:.1f}s] -> {out / (stem + '.audit.html')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
