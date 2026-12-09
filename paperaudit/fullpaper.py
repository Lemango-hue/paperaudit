"""A look over the WHOLE paper, part by part, for every claim whose verdict rests on the paper's text.

The verdict step sees a few retrieved passages per claim. That leaves two kinds of error, both measured by blind
expert judges on 15 real papers (bench/fullpaper): a claim shown in the results a few pages later is left CANNOT BE
ASSESSED, and a claim of several parts is VERIFIED when only one part is shown. Here one request gives a stronger
model every sentence of the paper with its id and asks, for each claim, to split it into its checkable parts and name,
for each part, the OTHER sentences that show it. Every answer is checked like any other citation: the sentence must
exist, must not be the claim's own or a restatement of it, and must be in a part of the paper that reports results
(results, methods, body text, a table or a figure caption; never the abstract, introduction, discussion or
conclusion); a part with figures needs a cited sentence that holds them, and the parts together must hold every
figure of the claim. A claim is VERIFIED only when every part is shown; when some are, it is verified in part and the
missing part is named. Claims backed by the data or by recomputed statistics are left as they are, and nothing is
contradicted here: a contradiction needs the referee of the verdict step."""
from __future__ import annotations

import json
import re

from .llm import warn
from .model import Document, Kind

# sections that only restate or interpret results: never independent evidence
NOT_EVIDENCE = {"abstract", "introduction", "related work", "discussion", "conclusion", "front matter", "references",
                "acknowledgments", "publisher page"}
FOUND_BY = "full-paper look"
# a verdict backed by the data or by recomputed statistics is not re-judged from the text
DATA_BASES = ("data cell", "recomputed from data", "statistics recomputed", "figure read from the image",
              "rough recomputation")

SYSTEM = """You check claims of a scientific paper against the WHOLE paper and its supplementary files. Every
sentence is given with its id; a supplement's ids start with its tag ("S1|p2.s4").

For each claim (its number, its text and the ids of the sentences that state it):
1. Split it into its checkable parts: 1 to 4 short parts that together say everything the claim says, each keeping
   its numbers (for example "unpaid work was 4.2% of positions" and "women held more of it").
2. For each part, give the ids of OTHER sentences of the paper that show that part itself: a results sentence that
   reports the measured data or statistics, a table row with the numbers, a methods sentence that states what was
   done, or a figure caption that describes the shown result. A part that nothing else shows gets [].

Rules:
- Never use the claim's own sentences, a sentence that restates the claim in other words, or a sentence from the
  abstract, introduction, discussion or conclusion. Never a sentence about other studies.
- A part with numbers needs a sentence (or table row) that holds those numbers.
- Make a part of its own of every ranking, generalisation or inference in the claim ("the most effective", "the
  strongest", "in all cell types", "highly significant", "acts as a reservoir", "causes"). It is shown only by a
  sentence that makes that exact comparison or test with its result; otherwise give it [].
- A figure or table caption shows a part only if it states the result itself (values, direction, significance),
  not if it only says what is plotted or how.
- A direction ("higher", "decreased") or a significance statement needs the sentence that reports it with its
  numbers or test.
- "reproduced_from_data" lists figures of the claim the tool already reproduced from the paper's data files: a part
  whose figures are all among them is shown; give it the sentences that also show it, or [] if there are none.
- Do not stretch: an empty list is a normal and frequent answer. At most 3 ids per part, copied exactly.

Reply with JSON only:
{"claims": [{"n": 3, "parts": [{"part": "short text", "sentences": ["p4.s12"]}]}]}"""

_NUM = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)(?![\w])")


def _nums(t: str) -> set[str]:
    out = set()
    for x in _NUM.findall(t or ""):
        x = x.replace(",", "")
        if re.fullmatch(r"(19|20)\d\d", x):  # a year is not a result
            continue
        try:
            out.add(f"{float(x):g}")
        except ValueError:
            pass
    return out


def _words(t: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2}


def _restates(a: str, b: str) -> bool:
    """b says the whole of a in nearly the same words (an abstract sentence repeated in the results). A shorter
    sentence that states one part of a compound claim is not a restatement: it may be that part's evidence."""
    wa, wb = _words(a), _words(b)
    return bool(wa) and len(wa & wb) / len(wa) > 0.8


def _data_nums(c: dict) -> set[str]:
    """Figures of the claim the tool already found in the paper's data files or reproduced from them."""
    return set().union(*[_nums(str(x.get("number", ""))) for x in c.get("data") or []
                         if not str(x.get("how", "")).startswith("conflict")] or [set()])


def _own_ids(c: dict) -> list[str]:
    return [m.group(1) for x in c.get("stated_at") or [] for m in [re.search(r"sentence (\S+?)\]", x)] if m]


def paper_lines(doc: Document, limit_chars: int = 240_000) -> str:
    out, sec, n = [], None, 0
    for s in doc.sentences:
        if s.kind in (Kind.REFERENCE, Kind.FRAGMENT) or s.section in ("references", "publisher page"):
            continue
        if s.section != sec:
            sec = s.section
            out.append(f"\n## {sec}")
        line = f"[{s.id}] {s.text}"
        n += len(line)
        if n > limit_chars:
            break
        out.append(line)
    return "\n".join(out)


def targets_of(claims: list[dict], circular: str) -> list[int]:
    """The claims to look at: those only their own sentence states, those verified in part, and those VERIFIED from
    the text alone (a claim backed by the data or by recomputed statistics is left as it is)."""
    out = []
    for c in claims:
        st, basis, det = c.get("status"), str(c.get("basis", "")), str(c.get("status_detail", ""))
        if st == "CANNOT BE ASSESSED" and (det == circular or det.startswith("verified in part")):
            out.append(c["n"])
        elif st == "VERIFIED":
            out.append(c["n"])
    return out


SUPP_CHARS = 120_000


def supp_lines(supp: dict | None) -> str:
    """The supplementary documents, each sentence id prefixed with the supplement's tag (S1|p2.s4)."""
    out, n = [], 0
    for k, (f, d) in enumerate(sorted((supp or {}).items()), 1):
        out.append(f"\n# SUPPLEMENT S{k}: {f}")
        for s in d.sentences:
            if s.kind in (Kind.REFERENCE, Kind.FRAGMENT) or s.section in ("references", "publisher page"):
                continue
            line = f"[S{k}|{s.id}] {s.text}"
            n += len(line)
            if n > SUPP_CHARS:
                return "\n".join(out)
            out.append(line)
    return "\n".join(out)


def _supp_map(supp: dict | None) -> dict:
    """S1|p2.s4 -> (file, sentence)."""
    return {f"S{k}|{s.id}": (f, s) for k, (f, d) in enumerate(sorted((supp or {}).items()), 1) for s in d.sentences}


def request(doc: Document, claims: list[dict], targets: list[int], supp: dict | None = None) -> str:
    by_n = {c.get("n"): c for c in claims}
    ask = []
    for n in targets:
        if n in by_n:
            a = {"n": n, "claim": by_n[n].get("claim", ""), "stated_in": _own_ids(by_n[n])}
            if _data_nums(by_n[n]):
                a["reproduced_from_data"] = sorted(_data_nums(by_n[n]))
            ask.append(a)
    extra = supp_lines(supp)
    return ("PAPER (every sentence with its id):\n" + paper_lines(doc)
            + (("\n\nSUPPLEMENTARY FILES:" + extra) if extra else "") + "\n\nCLAIMS TO CHECK:\n"
            + json.dumps(ask, ensure_ascii=False))


def apply(ans, doc: Document, claims: list[dict], pid: str, paper_file: str, targets: list[int],
          supp: dict | None = None) -> int:
    """Applies a model's answer (see SYSTEM) to the claims in place; returns how many claims it changed. Sets
    c["fullpaper"] = "all" | "some" | "none" for the status rule (see dossier._status)."""
    by_n = {c.get("n"): c for c in claims}
    sents = {s.id: s for s in doc.sentences}
    smap = _supp_map(supp)
    if isinstance(ans, list):  # some models answer the bare list
        ans = {"claims": ans}
    changed, seen = 0, set()
    for a in (ans or {}).get("claims", []) if isinstance(ans, dict) else []:
        c = by_n.get(a.get("n"))
        if not c or c.get("n") not in targets or c.get("n") in seen:
            continue
        seen.add(c.get("n"))
        dnums = _data_nums(c)
        own = set(_own_ids(c))
        own_text = " ".join(sents[i].text for i in own if i in sents) or c.get("claim", "")
        claim_nums = _nums(c.get("claim", ""))
        shown, missing, used = [], [], []
        parts = [p for p in a.get("parts") or [] if isinstance(p, dict) and str(p.get("part", "")).strip()]
        for p in parts:
            ok = []
            for sid in p.get("sentences") or []:
                sid = str(sid).strip()
                if sid in smap:  # a sentence of a supplementary file: every part of it reports material
                    f, s = smap[sid]
                    if s.kind in (Kind.REFERENCE, Kind.FRAGMENT, Kind.HEADING) or _restates(c.get("claim", ""), s.text):
                        continue
                    s.cite_file = f
                    ok.append(s)
                    continue
                s = sents.get(sid)
                if not s or s.id in own or s.kind in (Kind.REFERENCE, Kind.FRAGMENT, Kind.HEADING):
                    continue
                if s.section in NOT_EVIDENCE and s.kind not in (Kind.TABLE, Kind.CAPTION):
                    continue
                if _restates(own_text, s.text) or _restates(c.get("claim", ""), s.text):
                    continue
                ok.append(s)
            need = _nums(p["part"])
            if ok and need and not need <= set().union(*(_nums(s.text) for s in ok)) | dnums:
                ok = []  # the part's figures are in none of the sentences given for it
            by_data = bool(need) and need <= dnums  # every figure of the part was reproduced from the data
            (shown if ok or by_data else missing).append(p["part"].strip())
            used += [s for s in ok if s not in used]
        if not parts:
            continue
        # the parts together must say every figure of the claim: a part left out is a part not shown
        left = _nums(c.get("claim", "")) - set().union(*(_nums(p["part"]) for p in parts))
        if left:
            missing.append("the figure(s) " + ", ".join(sorted(left)))
        for s in used:
            c.setdefault("evidence", []).append({
                "quote": s.text, "role": "supports", "found_by": FOUND_BY,
                "cite": f"[{pid} · {getattr(s, 'cite_file', '') or paper_file} · p. {s.page} · {s.section} · sentence {s.id}]"})
        before = c.get("fullpaper")
        if shown and not missing:
            c["fullpaper"] = "all"
            c["rationale"] = (f"Every part is shown elsewhere in the paper ({', '.join(s.id for s in used)}). "
                              + str(c.get("rationale", ""))).strip()
        elif shown:
            c["fullpaper"] = "some"
            c["fullpaper_missing"] = "; ".join(missing)
            c["fullpaper_shown"] = "; ".join(shown)
        else:
            c["fullpaper"] = "none"
            c["fullpaper_missing"] = "; ".join(missing)
        changed += before != c["fullpaper"]
    return changed


def second_look(llm, doc: Document, claims: list[dict], pid: str, paper_file: str, targets: list[int],
                supp: dict | None = None) -> int:
    if not targets or llm is None:
        return 0
    model = getattr(llm, "second", None) or llm
    try:
        ans = model.complete_json(SYSTEM, request(doc, claims, targets, supp), max_tokens=8000)
    except Exception as e:
        warn(f"full-paper look: {type(e).__name__}: {str(e)[:160]}")
        return 0
    return apply(ans, doc, claims, pid, paper_file, targets, supp)

