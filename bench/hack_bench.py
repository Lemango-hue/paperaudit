"""Hackathon-style test on paper folders with data: plant errors, review, score.

    python bench/hack_bench.py --root kaggle_data/AI_Robotix_Hackathon_Papers --llm none --seeds 1 2 3 4

Plants, per paper and seed (on top of the general benchmark's plants: changed number the body confirms,
invented finding, overclaim):
  data-number  a decimal figure of an abstract sentence that the paper's DATA hold, changed by 20-45%
A plant counts as caught when the dossier flags the planted sentence:
  number / data-number  -> Not supported, or a data conflict, or the number reported missing
  fabricate             -> Not supported or Cannot be assessed
  overclaim             -> Partially supported / Not supported, or a causal/absolute-wording issue
False alarm: a claim that was not planted and gets Not supported.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))

from paperaudit.data import claim_numbers, find_support, load_data  # noqa: E402
from paperaudit.dossier import find_paper, review_paper  # noqa: E402
from paperaudit.ingest import load  # noqa: E402
from paperaudit.llm import make_llm  # noqa: E402
from run_bench import plant  # noqa: E402


def plant_data_number(doc, bundle, rng, used):
    cands = []
    for s in doc.sentences:
        if s.section != "abstract" or s.kind.value != "text" or s.id in used:
            continue
        for shown, f in find_support(s.text, bundle):
            if "." in shown and f.how == "cell":
                cands.append((s, shown))
    if not cands:
        return doc, None
    s, shown = rng.choice(cands)
    v = float(shown.rstrip("%").replace(",", ""))
    dec = len(shown.rstrip("%").split(".")[1])
    for _ in range(30):
        new = f"{v * rng.choice([0.6, 0.7, 0.8, 1.2, 1.3, 1.4]):.{dec}f}"
        if new != shown.rstrip("%") and float(new) > 0:
            break
    i = s.text.find(shown)
    if i < 0:
        return doc, None
    sents = [replace(x, text=x.text[:i] + new + x.text[i + len(shown):]) if x.id == s.id else x for x in doc.sentences]
    out = type(doc)(title=doc.title, source=doc.source, sentences=sents, references=doc.references)
    return out, {"type": "data-number", "sid": s.id, "was": shown, "now": new}


def plant_swap(doc, bundle, rng, used):
    """Swap two figures of one summary sentence that the data hold for two different groups."""
    from paperaudit.data import _groups

    cands = []
    for s in doc.sentences:
        if s.section not in ("abstract", "conclusion") or s.kind.value != "text" or s.id in used:
            continue
        hits = [(shown, f) for shown, f in find_support(s.text, bundle) if f.how == "cell" and "." in shown]
        for i in range(len(hits)):
            for j in range(i + 1, len(hits)):
                (xa, fa), (xb, fb) = hits[i], hits[j]
                same_col = fa.where.split(", column ")[-1] == fb.where.split(", column ")[-1]
                if same_col and fa.row != fb.row and _groups(fa.rw) and _groups(fb.rw) and xa != xb:
                    cands.append((s, xa, xb))
    if not cands:
        return doc, None
    s, xa, xb = rng.choice(cands)
    text = s.text.replace(xa, "@@A@@").replace(xb, xa).replace("@@A@@", xb)
    sents = [replace(x, text=text) if x.id == s.id else x for x in doc.sentences]
    return type(doc)(title=doc.title, source=doc.source, sentences=sents, references=doc.references),         {"type": "swap", "sid": s.id, "was": f"{xa}/{xb}", "now": f"{xb}/{xa}"}


def caught(k, claims):
    mine = [c for c in claims if any(k["sid"] in s for s in c["stated_at"])]
    for c in mine:
        v, iss = c["verdict"], " ".join(c["issues"])
        if k["type"] == "swap":
            if v == "Not supported":
                return True
        elif k["type"] in ("number", "data-number"):
            if v == "Not supported" or "Data conflict" in iss or (k["now"] in iss and "not found" in iss):
                return True
        elif k["type"] == "fabricate":
            if v in ("Not supported", "Cannot be assessed"):
                return True
        elif k["type"] == "overclaim":
            if v in ("Partially supported", "Not supported") or "Causal wording" in iss or "Absolute wording" in iss:
                return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="kaggle_data/AI_Robotix_Hackathon_Papers")
    ap.add_argument("--llm", default="none")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--tag", default="")
    ap.add_argument("--model", default=None, help="e.g. claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5")
    a = ap.parse_args()
    llm = make_llm(a.llm, a.model)
    tot, hit, fa, n_claims = {}, {}, 0, 0
    ex_hit, ex_n, ex_points = 0, 0, 0  # the expert assessment: planted sentences its concerns point at
    rows = []
    t0 = time.time()
    for folder in sorted(p for p in Path(a.root).iterdir() if p.is_dir()):
        base = load(find_paper(folder))
        bundle = load_data(folder, skip={find_paper(folder).name})
        for seed in a.seeds:
            rng = random.Random(f"hack-{seed}-{folder.name}")
            doc, key = plant(base, rng)
            data_plants = [plant_data_number, plant_swap] if seed % 2 else [plant_swap, plant_data_number]
            for fn in data_plants:  # alternate which data plant gets first pick of the data-backed sentences
                doc, dk = fn(doc, bundle, rng, {k["sid"] for k in key})
                if dk:
                    key.append(dk)
            d = review_paper(folder, llm=llm, doc=doc, run_code=False)
            planted = {k["sid"] for k in key}
            ex = d.get("expert") or {}
            ex_sids = {p["sid"] for p in ex.get("major", []) + ex.get("minor", [])}
            if ex:
                ex_points += len(ex.get("major", [])) + len(ex.get("minor", []))
            for k in key:
                if ex:
                    ex_n += 1
                    ex_hit += k["sid"] in ex_sids
                tot[k["type"]] = tot.get(k["type"], 0) + 1
                ok = caught(k, d["claims"])
                hit[k["type"]] = hit.get(k["type"], 0) + ok
                rows.append({"paper": folder.name, "seed": seed, **k, "caught": ok})
            for c in d["claims"]:
                if not any(sid in s for s in c["stated_at"] for sid in planted):
                    n_claims += 1
                    fa += c["verdict"] == "Not supported"
    det = sum(hit.values()) / max(1, sum(tot.values()))
    line = (f"| {time.strftime('%Y%m%d-%H%M%S')}-{a.tag or 'hack'} | {a.llm}{':' + a.model if a.model else ''} | {len(a.seeds)} seeds | "
            f"{det:.0%} | " + ", ".join(f"{t} {hit[t]}/{tot[t]}" for t in sorted(tot)) +
            f" | {fa}/{n_claims} = {fa / max(1, n_claims):.0%} | {time.time() - t0:.0f}s"
            + (f" · expert concerns on {ex_hit}/{ex_n} planted sentences ({ex_points} concerns)" if ex_n else "")
            + (f" · ${llm.cost():.2f} ({getattr(llm, 'usage', {}).get('calls', 0)} calls)" if llm else "") + " |")
    print(line)
    out = ROOT / "bench" / "HACK_BITACORA.md"
    if not out.exists():
        out.write_text("| run | llm | seeds | detection | by type | false alarms (Not supported on clean claims) | time |\n"
                       "|---|---|---|---|---|---|---|\n", encoding="utf-8")
    with out.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    (ROOT / "bench" / f"hack_last_{a.llm}{'_' + a.model if a.model else ''}.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
