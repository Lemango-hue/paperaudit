"""Applies the figure answers (bench/fullpaper/figs/*.json) to bench/fullpaper/after and refreshes the statuses."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from paperaudit.fullpaper import apply_figure
from paperaudit.dossier import refresh_status
idx = json.load(open("bench/fullpaper/figs/index.json"))
by_pid = {}
for x in idx:
    by_pid.setdefault(x["pid"], []).append(x)
tot = {}
for pid, xs in by_pid.items():
    f = f"bench/fullpaper/after/{pid}.json"
    d = json.load(open(f, encoding="utf-8"))
    before = sum(c["status"] == "VERIFIED" for c in d["claims"])
    added = 0
    for x in xs:
        a = f"bench/fullpaper/figs/{x['tag']}.json"
        if not os.path.exists(a):
            print("no answer", x["tag"]); continue
        txt = open(a, encoding="utf-8").read()
        added += apply_figure(json.loads(txt[min(i for i in (txt.find("{"), txt.find("[")) if i >= 0):]), x["ref"], x["page"],
                              d["claims"], pid, d["paper_file"])
    refresh_status(d)
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    after = sum(c["status"] == "VERIFIED" for c in d["claims"])
    print(f"{pid[:40]:40} parts shown by figures={added} verified {before}->{after}")
