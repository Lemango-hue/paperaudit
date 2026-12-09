"""Blind benchmark on real papers with planted (seeded) errors.

For every paper:
  1. ingest the PDF and measure extraction quality;
  2. plant errors in the paper's own summary (abstract / conclusion), chosen at random from a seed:
       number   - a figure in the abstract is changed (the body still has the true one)
       fabricate- an invented finding with an invented figure is added to the abstract
       overclaim- a hedged/associational sentence is rewritten as proof of causation
  3. run the audit on the planted paper;
  4. score automatically against the answer key (the key is never printed).

Metrics
  detect.<type>   planted error flagged (verdict not "supported", or an issue raised)
  extracted.<type> planted sentence produced at least one claim
  false_alarm     share of untouched abstract/conclusion claims judged contradicted/unsupported
                  (an upper bound: real papers do sometimes overstate)
  trace_rate      claims with at least one verified quote
  quote_ok        every quote is verbatim text of the sentence it cites (must be 100%)

  python bench/run_bench.py --llm ollama --split test --tag v2
"""

from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import sys
import time
from collections import Counter
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from paperaudit import audit  # noqa: E402
from paperaudit.ingest import load  # noqa: E402
from paperaudit.model import Document, Kind, Sentence, Verdict  # noqa: E402
from paperaudit.retrieve import SUMMARY_SECTIONS, numbers, tokens  # noqa: E402

BENCH = ROOT / "bench"
PAPERS = ROOT / "papers"
LOG = BENCH / "BITACORA.md"

_HEDGE = [
    (r"\bwas associated with\b", "caused"), (r"\bwere associated with\b", "caused"),
    (r"\bis associated with\b", "causes"), (r"\bare associated with\b", "cause"),
    (r"\bassociated with\b", "caused by"), (r"\bsuggests? that\b", "proves conclusively that"),
    (r"\bindicates? that\b", "proves conclusively that"), (r"\bmay\b", "will always"),
    (r"\bcould\b", "will always"), (r"\bcorrelated with\b", "caused"), (r"\bimproves?\b", "always improves"),
    (r"\boutperforms?\b", "always outperforms"), (r"\bcan\b", "will always"),
]


# ----------------------------------------------------------------- ingestion quality

def ingest_metrics(doc: Document) -> dict:
    body = [s for s in doc.sentences if s.kind == Kind.TEXT]
    garbage = [s for s in body if len(s.text.split()) < 4 or
               sum(ch.isalpha() for ch in s.text) / max(1, len(s.text)) < 0.55]
    secs = doc.sections()
    return {
        "sentences": len(doc.sentences),
        "text_sentences": len(body),
        "has_abstract": "abstract" in secs,
        "has_results": "results" in secs,
        "has_methods": "methods" in secs,
        "sections": secs,
        "references": len(doc.references),
        "citing_sentences": sum(1 for s in body if s.citations and s.citations != ["unresolved"]),
        "unresolved_citations": sum(1 for s in body if s.citations == ["unresolved"]),
        "table_rows": sum(1 for s in doc.sentences if s.kind == Kind.TABLE),
        "captions": sum(1 for s in doc.sentences if s.kind == Kind.CAPTION),
        "garbage_rate": round(len(garbage) / max(1, len(body)), 3),
        "long_sentence_rate": round(sum(1 for s in body if len(s.text) > 600) / max(1, len(body)), 3),
    }


# ----------------------------------------------------------------- planting errors

def _summary(doc: Document) -> list[Sentence]:
    # abstract and conclusion only: "front matter" is author lists and affiliations, not findings
    return [s for s in doc.sentences if s.kind == Kind.TEXT and s.section in ("abstract", "conclusion")
            and len(s.text) > 40]


def _body_numbers(doc: Document) -> set[str]:
    out: set[str] = set()
    for s in doc.body():
        if s.section not in SUMMARY_SECTIONS:
            out |= numbers(s.text)
    return out


def plant(doc: Document, rng: random.Random) -> tuple[Document, list[dict]]:
    sents = list(doc.sentences)
    pos = {s.id: i for i, s in enumerate(sents)}
    summary = _summary(doc)
    body_nums = _body_numbers(doc)
    all_nums = body_nums | set().union(*(numbers(s.text) for s in doc.sentences)) if doc.sentences else set()
    key: list[dict] = []
    used: set[str] = set()

    # 1. change a finding-like number (decimal, percentage or >= 10) that the body confirms
    def finding_nums(s: Sentence) -> list[str]:
        if re.search(r"\bdoi\b|10\.\d{4,}/|https?://|©|copyright|received|accepted|published", s.text, re.I):
            return []
        good = []
        for n in numbers(s.text) & body_nums:
            if re.search(r"[A-Z][\w-]*[ -]v?" + re.escape(n) + r"(?![\d.]*%)", s.text):
                continue  # a name or version ("Llama 3.1", "GPT-4.5"), not a finding
            v = float(n)
            if "." in n or v >= 10 or re.search(re.escape(n) + r"\s?%", s.text):
                good.append(n)
        return sorted(good)

    cands = [s for s in summary if s.section == "abstract" and finding_nums(s)]
    rng.shuffle(cands)
    for s in cands[:1]:
        n = rng.choice(finding_nums(s))
        m = re.search(r"(?<![\w.])" + re.escape(n).replace(r"\.", r"[.,]") + r"(?![\d])", s.text)
        if not m:
            # number may be written with a thousands separator or trailing zeros
            for raw in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", s.text):
                if numbers(raw.group(0)) == {n}:
                    m = raw
                    break
        if not m:
            continue
        val = float(n)
        for _ in range(20):
            factor = rng.choice([0.5, 0.6, 1.5, 1.7, 2.0, 2.5])
            new = val * factor
            txt = f"{new:.{max(0, len(n.split('.')[1]) if '.' in n else 0)}f}"
            if txt not in all_nums and numbers(txt) and not (numbers(txt) & all_nums):
                break
        new_text = s.text[:m.start()] + txt + s.text[m.end():]
        sents[pos[s.id]] = replace(s, text=new_text)
        used.add(s.id)
        key.append({"type": "number", "sid": s.id, "was": n, "now": txt})

    # 2. invent a finding
    if summary:
        anchor = rng.choice(summary)
        vocab = Counter(t for s in doc.body() for t in re.findall(r"\b[a-z]{6,}\b", s.text.lower())
                        if t not in ("however", "although", "between", "different", "results", "during",
                                     "patients", "including", "compared", "present", "showed", "significant"))
        common = [w for w, _ in vocab.most_common(40)]
        if len(common) >= 2:
            a, b = rng.sample(common[:25], 2)
            pct = round(rng.uniform(21, 79), 1)
            while str(pct) in all_nums:
                pct = round(rng.uniform(21, 79), 1)
            fake = rng.choice([
                f"In addition, {a} reduced {b} by {pct}% (p < 0.001).",
                f"Moreover, {a} increased {b} by {pct}% relative to baseline (p = 0.003).",
                f"Notably, {a} was independently associated with a {pct}% lower rate of {b}.",
            ])
            fid = anchor.id + "x"
            sents.insert(pos[anchor.id] + 1, Sentence(fid, fake, anchor.page, anchor.section, Kind.TEXT))
            pos = {s.id: i for i, s in enumerate(sents)}
            key.append({"type": "fabricate", "sid": fid, "text": fake})

    # 3. overclaim
    cands = [s for s in summary if s.id not in used and any(re.search(p, s.text, re.I) for p, _ in _HEDGE)]
    rng.shuffle(cands)
    for s in cands[:1]:
        for p, rep in _HEDGE:
            if re.search(p, s.text, re.I):
                new_text = re.sub(p, rep, s.text, count=1, flags=re.I)
                sents[pos[s.id]] = replace(sents[pos[s.id]], text=new_text)
                key.append({"type": "overclaim", "sid": s.id, "pattern": p})
                break

    return Document(doc.title, doc.source, sents, doc.references), key


# ----------------------------------------------------------------- scoring

def score(doc: Document, rep, key: list[dict]) -> dict:
    planted = {k["sid"]: k for k in key}
    res = {"detect": {}, "extracted": {}}
    for k in key:
        claims = [a for a in rep.audits if k["sid"] in a.claim.source_ids]
        res["extracted"][k["type"]] = bool(claims)
        if k["type"] == "overclaim":
            hit = any(a.verdict != Verdict.SUPPORTED or a.issues for a in claims)
        else:
            hit = any(a.verdict in (Verdict.CONTRADICTED, Verdict.UNSUPPORTED, Verdict.PARTIAL) for a in claims)
        res["detect"][k["type"]] = hit
    clean_summary = [a for a in rep.audits
                     if a.claim.source_ids and not set(a.claim.source_ids) & set(planted)
                     and all((doc.get(i) and doc.get(i).section in SUMMARY_SECTIONS) for i in a.claim.source_ids)]
    res["clean_summary_claims"] = len(clean_summary)
    res["false_alarms"] = sum(1 for a in clean_summary if a.verdict in (Verdict.CONTRADICTED, Verdict.UNSUPPORTED))
    quotes = [(e, doc.get(e.sentence_id)) for a in rep.audits for e in a.evidence]
    res["quotes"] = len(quotes)
    res["quote_ok"] = sum(1 for e, s in quotes if s and e.quote in s.text)
    res["claims"] = len(rep.audits)
    res["traced"] = sum(1 for a in rep.audits if a.evidence)
    res["verdicts"] = dict(Counter(a.verdict.value for a in rep.audits))
    return res


# ----------------------------------------------------------------- driver

def split_of(i: int) -> str:
    return "dev" if i % 3 == 0 else "test"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", default="none")
    ap.add_argument("--model", default=None)
    ap.add_argument("--split", default="all", choices=["dev", "test", "all"])
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--tag", default="")
    ap.add_argument("--max-claims", type=int, default=30)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--papers", default=str(PAPERS), help="another pool: every paper in it is dev (dev2)")
    ap.add_argument("--show", action="store_true", help="print per-paper details (dev split only)")
    a = ap.parse_args()

    pool = Path(a.papers)
    extra = pool.resolve() != PAPERS.resolve()
    manifest = json.loads((pool / "manifest.json").read_text(encoding="utf-8"))
    sp = (lambda i: "dev2") if extra else split_of
    items = [(i, m) for i, m in enumerate(manifest) if extra or a.split == "all" or split_of(i) == a.split]
    if extra:
        a.split = "dev2"
    if a.limit:
        items = items[: a.limit]
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + (f"-{a.tag}" if a.tag else "")
    run_dir = BENCH / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for i, m in items:
        p = pool / m["file"]
        t0 = time.time()
        try:
            doc = load(p)
        except Exception as e:
            rows.append({"file": m["file"], "error": f"ingest: {e}"})
            print("INGEST FAIL", m["file"], e, flush=True)
            continue
        im = ingest_metrics(doc)
        rng = random.Random(f"{a.seed}-{m['id']}")
        pdoc, key = plant(doc, rng)
        try:
            rep = audit(pdoc, llm=a.llm, model=a.model, max_claims=a.max_claims, workers=a.workers)
        except Exception as e:
            rows.append({"file": m["file"], "error": f"audit: {type(e).__name__}: {e}", "ingest": im})
            print("AUDIT FAIL", m["file"], e, flush=True)
            continue
        sc = score(pdoc, rep, key)
        row = {"file": m["file"], "split": sp(i), "source": m["source"], "seconds": round(time.time() - t0, 1),
               "ingest": im, "score": sc}
        rows.append(row)
        (run_dir / f"{p.stem}.audit.json").write_text(json.dumps(rep.to_dict(), ensure_ascii=False, indent=1),
                                                      encoding="utf-8")
        (run_dir / f"{p.stem}.key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
        det = " ".join(f"{t}={'Y' if v else 'n'}" for t, v in sc["detect"].items())
        print(f"[{len(rows)}/{len(items)}] {m['file']}: {sc['claims']} claims, {det}, "
              f"fa {sc['false_alarms']}/{sc['clean_summary_claims']}, {row['seconds']}s", flush=True)
        if a.show and sp(i) != "test":
            print("   ingest:", {k: v for k, v in im.items() if k != "sections"}, im["sections"])

    summary = summarize(rows)
    summary.update({"run": run_id, "llm": a.llm, "model": a.model, "split": a.split, "papers": len(items)})
    (run_dir / "summary.json").write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False,
                                                     indent=1), encoding="utf-8")
    log(summary)
    print(json.dumps(summary, indent=1))


def summarize(rows: list[dict]) -> dict:
    ok = [r for r in rows if "score" in r]
    det, ext = Counter(), Counter()
    tot = Counter()
    for r in ok:
        for t, v in r["score"]["detect"].items():
            tot[t] += 1
            det[t] += v
            ext[t] += r["score"]["extracted"][t]
    q = sum(r["score"]["quotes"] for r in ok)
    qok = sum(r["score"]["quote_ok"] for r in ok)
    cl = sum(r["score"]["claims"] for r in ok)
    tr = sum(r["score"]["traced"] for r in ok)
    fa = sum(r["score"]["false_alarms"] for r in ok)
    cs = sum(r["score"]["clean_summary_claims"] for r in ok)
    ing = [r["ingest"] for r in ok]
    return {
        "errors": len(rows) - len(ok),
        "detect": {t: f"{det[t]}/{tot[t]}" for t in tot},
        "detect_rate": round(sum(det.values()) / max(1, sum(tot.values())), 3),
        "extracted": {t: f"{ext[t]}/{tot[t]}" for t in tot},
        "false_alarm": round(fa / max(1, cs), 3),
        "trace_rate": round(tr / max(1, cl), 3),
        "quote_ok": round(qok / max(1, q), 4),
        "claims_per_paper": round(cl / max(1, len(ok)), 1),
        "ingest": {
            "abstract": f"{sum(i['has_abstract'] for i in ing)}/{len(ing)}",
            "results": f"{sum(i['has_results'] for i in ing)}/{len(ing)}",
            "methods": f"{sum(i['has_methods'] for i in ing)}/{len(ing)}",
            "with_references": f"{sum(i['references'] > 0 for i in ing)}/{len(ing)}",
            "garbage_rate": round(statistics.mean(i["garbage_rate"] for i in ing), 3) if ing else None,
            "table_rows_avg": round(statistics.mean(i["table_rows"] for i in ing), 1) if ing else None,
        },
        "seconds_per_paper": round(statistics.mean(r["seconds"] for r in ok), 1) if ok else None,
    }


def log(s: dict) -> None:
    if not LOG.exists():
        LOG.write_text("# Bitácora de pruebas\n\nCada corrida del banco de pruebas queda anotada aquí "
                       "automáticamente.\n\n| corrida | juez | parte | artículos | detección | por tipo | "
                       "falsas alarmas | con evidencia | citas exactas | lectura (resumen/result./métodos/refs) "
                       "| basura | s/artículo | fallos |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n",
                       encoding="utf-8")
    ing = s["ingest"]
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"| {s['run']} | {s['llm']}{':' + s['model'] if s['model'] else ''} | {s['split']} | {s['papers']} "
                f"| {s['detect_rate']:.0%} | {', '.join(f'{k} {v}' for k, v in s['detect'].items())} "
                f"| {s['false_alarm']:.0%} | {s['trace_rate']:.0%} | {s['quote_ok']:.1%} "
                f"| {ing['abstract']} / {ing['results']} / {ing['methods']} / {ing['with_references']} "
                f"| {ing['garbage_rate']} | {s['seconds_per_paper']} | {s['errors']} |\n")


if __name__ == "__main__":
    main()
