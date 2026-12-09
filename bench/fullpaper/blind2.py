"""Blind judge set: every VERIFIED / CONTRADICTED claim of the dossiers in bench/fullpaper/after, mixed with the
original verdicts' origin hidden. Usage: python bench/fullpaper/blind2.py"""
import json, glob, random, os
random.seed(11)
os.makedirs("bench/fullpaper/blind", exist_ok=True)
key = {}
for f in sorted(glob.glob("bench/fullpaper/after/*.json")):
    d = json.load(open(f, encoding="utf-8")); pid = d["paper_id"]
    items = []
    for c in d["claims"]:
        if c["status"] not in ("VERIFIED", "CONTRADICTED"):
            continue
        ev = [{"where": e.get("cite", ""), "text": e.get("quote", "")} for e in c.get("evidence") or []
              if str(e.get("role", "")).startswith(("supports", "reports", "contradicts"))][:6]
        data = [{"number": x.get("number"), "how": x.get("how"), "where": x.get("cite", "")} for x in c.get("data") or []][:4]
        figs = [{"figure": x.get("figure"), "page_image": "C:/Users/PC/Siencia/bench/fullpaper/figs/" + pid + "__" + "figure_" + x.get("figure", "").split()[-1].rstrip("ABCDEFGHIJ").lower() + ".png",
                 "what_the_tool_read": x.get("seen"), "for_part": x.get("part", "")}
                for x in c.get("figure_checks") or [] if x.get("found_by")]
        items.append({"claim": c["claim"], "tool_says": c["status"], "evidence": ev, "data": data, "figure_readings": figs,
                      "tool_reason": str(c.get("rationale", ""))[:400], "_n": c["n"], "_fp": c.get("fullpaper", ""),
                      "_basis": c.get("basis", "")})
    random.shuffle(items)
    pub = []
    for i, it in enumerate(items, 1):
        key[pid + "#" + str(i)] = {"n": it["_n"], "status": it["tool_says"], "fp": it["_fp"], "basis": it["_basis"]}
        pub.append(dict(id=i, **{k: v for k, v in it.items() if not k.startswith("_")}))
    json.dump({"pid": pid, "paper_text_file": "C:/Users/PC/Siencia/bench/fullpaper/prompts/" + pid + ".txt", "items": pub},
              open("bench/fullpaper/blind/" + pid + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(key, open("bench/fullpaper/blind_key.json", "w"), indent=1)
print(len(key))
