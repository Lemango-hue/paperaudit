"""Applies the session models' answers (bench/fullpaper/answers/*.json) through the real second_look() code and
refresh_status(), and writes before/after counts plus what the judges must check. Usage: python bench/fullpaper/apply.py"""
import json, glob, os, sys, re
sys.path.insert(0, os.getcwd())
from paperaudit.ingest import load
from paperaudit.dossier import refresh_status
from paperaudit.fullpaper import apply as fp_apply


def supplements(pdf):
    """Every PDF of the paper's folder except the paper itself, as the pipeline loads them (review_paper)."""
    from pathlib import Path
    folder = Path(pdf).parent
    out = {}
    for p in sorted(folder.rglob("*.pdf")):
        if p.resolve() != Path(pdf).resolve():
            try:
                out[p.relative_to(folder).as_posix()] = load(p)
            except Exception:
                pass
    return out


class Replay:
    def __init__(self, ans): self.ans = ans
    def complete_json(self, system, user, max_tokens=0): return self.ans


os.makedirs("bench/fullpaper/after", exist_ok=True)
os.makedirs("bench/fullpaper/judge", exist_ok=True)
tot_b, tot_a = {}, {}
for m in sorted(glob.glob("bench/fullpaper/prompts/*.json")):
    meta = json.load(open(m))
    pid = meta["pid"]
    a = f"bench/fullpaper/answers/{pid}.json"
    if not os.path.exists(a):
        print("no answer:", pid); continue
    txt = open(a, encoding="utf-8").read()
    ans = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
    d = json.load(open(meta["dossier"], encoding="utf-8"))
    before = {c["n"]: c["status"] for c in d["claims"]}
    doc = load(meta["pdf"])
    n = fp_apply(ans, doc, d["claims"], pid, d["paper_file"], meta["targets"], supplements(meta["pdf"]))
    refresh_status(d)
    sents = {s.id: s.text for s in doc.sentences}
    changed = []
    for c in d["claims"]:
        b = before[c["n"]]
        tot_b[b] = tot_b.get(b, 0) + 1
        tot_a[c["status"]] = tot_a.get(c["status"], 0) + 1
        if b != c["status"]:
            ev = [e for e in c.get("evidence") or [] if e.get("found_by") == "full-paper look"]
            changed.append({"n": c["n"], "claim": c["claim"], "before": b, "after": c["status"],
                            "own_sentences": [sents.get(x, "") for x in [mm.group(1) for s_ in c.get("stated_at") or []
                                              for mm in [re.search(r"sentence (\S+?)\]", s_)] if mm]],
                            "new_evidence": [{"where": e["cite"], "text": e["quote"]} for e in ev],
                            "rationale": c.get("rationale", "")})
    json.dump(d, open(f"bench/fullpaper/after/{pid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    json.dump({"pid": pid, "pdf": meta["pdf"], "changed": changed}, open(f"bench/fullpaper/judge/{pid}.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{pid[:40]:40} answered-with-evidence={n:2d} changed={len(changed):2d}")
print("before", tot_b)
print("after ", tot_a)
