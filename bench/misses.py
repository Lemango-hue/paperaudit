"""List missed planted errors and false alarms of a DEV run (refuses test runs).

python bench/misses.py bench/runs/<run_id>
"""
import json
import sys
from pathlib import Path

run = Path(sys.argv[1])
summ = json.loads((run / "summary.json").read_text(encoding="utf-8"))
if summ["summary"]["split"] not in ("dev", "dev2"):
    sys.exit("only dev runs may be inspected")
for row in summ["rows"]:
    if "score" not in row:
        print("ERROR", row)
        continue
    stem = Path(row["file"]).stem
    key = json.loads((run / f"{stem}.key.json").read_text(encoding="utf-8"))
    rep = json.loads((run / f"{stem}.audit.json").read_text(encoding="utf-8"))
    audits = rep["audits"]
    for k in key:
        if row["score"]["detect"].get(k["type"]):
            continue
        print(f"\n### MISS {k['type']} in {stem} ({k['sid']})")
        print("   key:", {x: v for x, v in k.items() if x != "sid"})
        for a in audits:
            if k["sid"] in a["claim"]["source_ids"]:
                print("   claim:", a["claim"]["text"][:300])
                print("   verdict:", a["verdict"], a.get("issues"))
                print("   why:", a["rationale"][:400])
                for e in a["evidence"][:3]:
                    print("     ev", e["sentence_id"], e["role"], e["quote"][:200])
    planted = {k["sid"] for k in key}
    for a in audits:
        ids = a["claim"]["source_ids"]
        if a["verdict"] in ("contradicted", "unsupported") and ids and not set(ids) & planted \
                and a["claim"].get("section") in ("abstract", "conclusion"):
            print(f"\n--- FALSE ALARM? {stem} {ids} {a['verdict']}")
            print("   claim:", a["claim"]["text"][:300])
            print("   why:", a["rationale"][:400])
