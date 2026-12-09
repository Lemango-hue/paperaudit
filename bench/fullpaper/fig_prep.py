"""For each dossier in bench/fullpaper/after: the figure-look requests (paperaudit/fullpaper.py FIGURE_PARTS), one per
figure, with the page image saved as PNG so a session model can read it."""
import json, glob, os, sys
sys.path.insert(0, os.getcwd())
from pathlib import Path
from paperaudit.ingest import load
from paperaudit.fullpaper import FIGURE_PARTS, figure_targets, figure_request
from paperaudit.figures import _page_png
idx = []
for m in sorted(glob.glob("bench/fullpaper/prompts/*.json")):
    meta = json.load(open(m)); pid = meta["pid"]
    d = json.load(open(f"bench/fullpaper/after/{pid}.json", encoding="utf-8"))
    doc = load(meta["pdf"])
    for ref, items in sorted(figure_targets(doc, d["claims"]).items(), key=lambda kv: -len(kv[1]))[:8]:
        user, page = figure_request(doc, ref, items)
        tag = f"{pid}__{ref.replace(' ', '_')}"
        png = _page_png(Path(meta["pdf"]), page)
        if not png:
            continue
        open(f"bench/fullpaper/figs/{tag}.png", "wb").write(png)
        open(f"bench/fullpaper/figs/{tag}.txt", "w", encoding="utf-8").write(
            "SYSTEM:\n" + FIGURE_PARTS + "\n\nIMAGE: C:/Users/PC/Siencia/bench/fullpaper/figs/" + tag + ".png\n\nUSER:\n" + user)
        idx.append({"tag": tag, "pid": pid, "ref": ref, "page": page})
json.dump(idx, open("bench/fullpaper/figs/index.json", "w"), indent=1)
print(len(idx), "figure requests;", len({x['pid'] for x in idx}), "papers")
