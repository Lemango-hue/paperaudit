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
        c["fullpaper_parts"] = {"shown": list(shown), "missing": list(missing)}  # for the figure look
        c.setdefault("rationale_first_look", c.get("rationale", ""))  # the verdict step's words, kept for the record
        if shown and not missing:
            c["fullpaper"] = "all"
            # this check has the last word: the first look's "only part of it" would contradict the status
            c["rationale"] = f"Every part is shown elsewhere in the paper: {'; '.join(shown)} ({', '.join(s.id for s in used)})."
        elif shown:
            c["fullpaper"] = "some"
            c["fullpaper_missing"] = "; ".join(missing)
            c["fullpaper_shown"] = "; ".join(shown)
            c["rationale"] = f"Only part of it is shown elsewhere in the paper: {'; '.join(shown)}. Not shown: {'; '.join(missing)}."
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



# ------------------------------------------------------------------ the figures, read from the image

FIGURE_PARTS = """You check parts of claims of a scientific paper against ONE of its figures. You get an image of the
page that holds the figure, its caption, and for each claim the parts that the paper's text does not show. For each
part, look only at what the figure itself shows (axes, bars, points, curves, labels, printed values) and say:
- "shown": true only if the figure visibly shows that part: its direction, its groups or conditions, and any number
  it gives. A number counts only if it is PRINTED in the figure (a label, an annotation, a table cell), never a value
  estimated from the position of a point or bar.
- "seen": one short sentence of what you see that shows it (panel, groups, printed values), or why it is not shown.
Never guess. A part about something the figure does not plot is not shown.

Reply with JSON only:
{"parts": [{"n": 3, "part": "the part, copied", "shown": true, "panel": "B", "seen": "..."}]}"""

MAX_FIG_CALLS = 8  # figures read per paper


def figure_targets(doc: Document, claims: list[dict]) -> dict[str, list[tuple[int, list[str]]]]:
    """figure label -> [(claim n, its parts the text does not show)], for the claims left in part or not at all whose
    own sentences (or the missing parts) name the figure."""
    from .figures import _figure_captions
    from .ingest import figure_refs

    caps = _figure_captions(doc)
    sents = {s.id: s for s in doc.sentences}
    out: dict[str, list] = {}
    for c in claims:
        parts = (c.get("fullpaper_parts") or {}).get("missing") or []
        parts = [p for p in parts if not p.startswith("the figure(s) ")]
        if c.get("fullpaper") not in ("some", "none") or not parts:
            continue
        # the figure is often named a sentence or two away from the claim ("... (Fig. 2B). In contrast, ...")
        order = [s.id for s in doc.sentences]
        pos = {sid: k for k, sid in enumerate(order)}
        near = [order[j] for i in _own_ids(c) if i in pos
                for j in range(max(0, pos[i] - 2), min(len(order), pos[i] + 3))]
        texts = [c.get("claim", "")] + [sents[i].text for i in near if i in sents] + parts
        refs = set().union(*(figure_refs(t) for t in texts)) & caps.keys()
        for r in sorted(refs):
            out.setdefault(r, []).append((c["n"], parts))
    return out


def figure_request(doc: Document, ref: str, items: list[tuple[int, list[str]]]) -> tuple[str, int]:
    from .figures import _figure_captions

    cap = _figure_captions(doc)[ref]
    ask = [{"n": n, "parts": parts} for n, parts in items]
    return (f"Figure: {ref.title()} (on page {cap.page} of the image)\nCaption: {cap.text[:1500]}\n\nPARTS TO CHECK:\n"
            + json.dumps(ask, ensure_ascii=False)), cap.page


def apply_figure(ans, ref: str, page: int, claims: list[dict], pid: str, paper_file: str) -> int:
    """Parts the figure shows move from missing to shown, each recorded as a figure check read from the image; a claim
    whose every part is now shown becomes "all". Returns how many parts were added."""
    if isinstance(ans, list):
        ans = {"parts": ans}
    by_n = {c.get("n"): c for c in claims}
    added = 0
    for a in (ans or {}).get("parts", []) if isinstance(ans, dict) else []:
        if not isinstance(a, dict) or a.get("shown") is not True:
            continue
        c = by_n.get(a.get("n"))
        fp = (c or {}).get("fullpaper_parts") or {}
        part = str(a.get("part", "")).strip()
        match = next((m for m in fp.get("missing", []) if m.strip().lower() == part.lower()), None)
        seen = re.sub(r"\s+", " ", str(a.get("seen") or "")).strip()[:300]
        if not c or match is None or not seen:
            continue
        need = _nums(match)
        if need and not need <= _nums(seen):  # a number of the part must be among the printed values seen
            continue
        panel = str(a.get("panel") or "").strip()
        label = ref.title() + (panel.upper() if re.fullmatch(r"[A-Za-z]", panel) else "")
        fp["missing"].remove(match)
        fp.setdefault("shown", []).append(match)
        c.setdefault("figure_checks", []).append({
            "figure": label, "page": page, "verdict": "supports", "seen": seen, "part": match, "found_by": FOUND_BY,
            "cite": f"[{pid} · {paper_file} · p. {page} · {label} (read from the image)]"})
        added += 1
        c["fullpaper_shown"] = "; ".join(fp["shown"])
        c["fullpaper_missing"] = "; ".join(fp["missing"])
        if not fp["missing"]:
            c["fullpaper"] = "all"
            c["rationale"] = (f"Every part is shown elsewhere in the paper or in its figures: {'; '.join(fp['shown'])} "
                              f"({label} read from the image: {seen}).")
        elif fp["shown"]:
            c["fullpaper"] = "some"
            c["rationale"] = (f"Only part of it is shown elsewhere in the paper or in its figures: {'; '.join(fp['shown'])}. "
                              f"Not shown: {'; '.join(fp['missing'])}.")
    return added


def figure_look(llm, pdf, doc: Document, claims: list[dict], pid: str, paper_file: str) -> int:
    """Reads, from the image, the figures that the claims left in part name, for the parts the text does not show."""
    from pathlib import Path

    from .figures import _page_png

    model = getattr(llm, "second", None) or getattr(llm, "referee", None) or llm
    if not model or not getattr(model, "vision", False) or Path(pdf).suffix.lower() != ".pdf":
        return 0
    added = 0
    targets = figure_targets(doc, claims)
    for ref, items in sorted(targets.items(), key=lambda kv: -len(kv[1]))[:MAX_FIG_CALLS]:
        user, page = figure_request(doc, ref, items)
        png = _page_png(Path(pdf), page)
        if not png:
            continue
        try:
            ans = model.complete_json_images(FIGURE_PARTS, user, [png], max_tokens=3000)
        except Exception as e:
            warn(f"figure look: {ref} of {pid}: {type(e).__name__}: {str(e)[:120]}")
            continue
        added += apply_figure(ans, ref, page, claims, pid, paper_file)
    return added
