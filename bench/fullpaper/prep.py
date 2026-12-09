"""Writes, for each reviewed paper, the full-paper-look request the pipeline would send (paperaudit/fullpaper.py), so a
model in the Claude session can answer it without API credit. Usage: python bench/fullpaper/prep.py"""
import json, glob, os, sys
sys.path.insert(0, os.getcwd())
from paperaudit.ingest import load
from paperaudit.dossier import CIRCULAR
from paperaudit.fullpaper import SYSTEM, request, targets_of

ROOTS = {"out_final4": "papers_final", "out_v20bk": "kaggle_data/AI_Robotix_Hackathon_Papers"}
os.makedirs("bench/fullpaper/prompts", exist_ok=True)
for out, src in ROOTS.items():
    for f in sorted(glob.glob(f"{out}/*/dossier.json")):
        d = json.load(open(f, encoding="utf-8"))
        pid = d["paper_id"]
        pdf = os.path.join(src, pid, d["paper_file"])
        doc = load(pdf)
        targets = targets_of(d["claims"], CIRCULAR)
        open(f"bench/fullpaper/prompts/{pid}.txt", "w", encoding="utf-8").write(
            "SYSTEM:\n" + SYSTEM + "\n\nUSER:\n" + request(doc, d["claims"], targets))
        json.dump({"pid": pid, "dossier": f, "pdf": pdf, "targets": targets}, open(f"bench/fullpaper/prompts/{pid}.json", "w"))
        print(pid, len(targets))
