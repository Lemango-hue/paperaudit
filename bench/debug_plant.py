"""Debug one planted error: plant a seed into one paper, review it with a backend, show the claims of the sentence.

  python bench/debug_plant.py 01_Meigs_2008_Type_2_Diabetes 1 --llm anthropic --model claude-haiku-5-5
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))

import hack_bench as hb  # noqa: E402
from paperaudit.data import load_data  # noqa: E402
from paperaudit.dossier import find_paper, review_paper  # noqa: E402
from paperaudit.ingest import load  # noqa: E402
from paperaudit.llm import make_llm  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paper")
    ap.add_argument("seed", type=int)
    ap.add_argument("--root", default="kaggle_data/AI_Robotix_Hackathon_Papers")
    ap.add_argument("--llm", default="none")
    ap.add_argument("--model", default=None)
    ap.add_argument("--only", default="", help="type of plant to show (number, data-number, ...)")
    a = ap.parse_args()
    folder = Path(a.root) / a.paper
    base = load(find_paper(folder))
    bundle = load_data(folder, skip={find_paper(folder).name})
    rng = random.Random(f"hack-{a.seed}-{folder.name}")
    doc, key = hb.plant(base, rng)
    plants = [hb.plant_data_number, hb.plant_swap] if a.seed % 2 else [hb.plant_swap, hb.plant_data_number]
    for fn in plants:
        doc, dk = fn(doc, bundle, rng, {k["sid"] for k in key})
        if dk:
            key.append(dk)
    d = review_paper(folder, llm=make_llm(a.llm, a.model), doc=doc, run_code=False)
    for k in key:
        if a.only and k["type"] != a.only:
            continue
        print("PLANT", json.dumps(k, ensure_ascii=False), "caught:", hb.caught(k, d["claims"]))
        sent = next((s.text for s in doc.sentences if s.id == k["sid"]), "")
        print("  sentence:", sent[:300])
        for c in d["claims"]:
            if any(k["sid"] in s for s in c["stated_at"]):
                print("  claim", c["n"], c["verdict"], "|", c["claim"][:200])
                print("    issues:", c["issues"])
                print("    data:", [(x.get("number"), x.get("how")) for x in c.get("data") or []])
        if not any(any(k["sid"] in s for s in c["stated_at"]) for c in d["claims"]):
            print("  NO CLAIM STATED AT THIS SENTENCE; claims:", [c["stated_at"][:1] for c in d["claims"]][:20])


if __name__ == "__main__":
    main()
