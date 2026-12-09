"""Figures read from the image: a model that sees pictures (Claude) is shown the page that holds a figure, with the
figure's caption and the claims that rest on it, and says what the figure itself shows for each claim.

What it adds to a dossier is a *figure check* per claim: supports / contradicts / unclear, with what was read off
the figure and a citation to the page and the figure ("[pid · paper.pdf · p. 3 · Figure 2 (read from the image)]").
It never invents a quote: what the model saw is reported as its reading of the figure, not as text of the paper.
A reading that differs from the claim is shown on the claim, never turned into an accusation (values read off a plot
are approximate); a claim that only its own sentence states, and whose figure shows it with every figure the claim
gives, is verified by the figure (see dossier._status4).
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

from .ingest import figure_refs
from .llm import warn
from .model import Document, Kind

FIGURE_SYSTEM = """You check claims of a scientific paper against one of its figures. You get an image of the page
that holds the figure, the figure's caption, and the claims that rest on it. For each claim, look only at what the
figure itself shows (axes, bars, points, curves, labels, values you can read) and say whether it:
- "supports": the figure visibly shows what the claim states (the direction, the groups, and any value the claim
  gives that can be read off the figure, within what reading a plot allows);
- "contradicts": the figure visibly shows something else (another direction, other groups, a clearly different
  value);
- "unclear": the figure does not show it, cannot be read well enough, or the claim is about something the figure
  does not plot.
Never guess a value you cannot read. Name the panel when the figure has panels. Describe what you saw in one short
sentence with the values you read.
Answer with JSON only: {"checks": [{"claim": 1, "verdict": "supports|contradicts|unclear", "panel": "A",
"seen": "..."}]}"""

MAX_FIGURES = 8      # figures read per paper (each is one model call with one page image)
MAX_CLAIMS = 6       # claims checked against one figure
ZOOM = 1.6           # page rendering: about 1000 x 1300 pixels for a letter page


def _figure_captions(doc: Document) -> dict[str, object]:
    """'figure 2' -> the caption sentence (the first that starts with that label)."""
    out: dict[str, object] = {}
    for s in doc.sentences:
        if s.kind != Kind.CAPTION:
            continue
        m = re.match(r"\s*(?:Extended Data\s+)?(fig(?:ure)?)\.?\s*(s?\d+)", s.text, re.I)
        if m:
            out.setdefault(f"figure {m.group(2).lower()}", s)
    return out


def _page_png(pdf: Path, page: int) -> bytes | None:
    try:
        import fitz  # PyMuPDF

        with fitz.open(pdf) as d:
            if not 1 <= page <= len(d):
                return None
            pix = d[page - 1].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM))
            return pix.tobytes("png")
    except Exception as e:  # a page that cannot be drawn: no figure check for it
        warn(f"figures: page {page} of {pdf.name} could not be drawn: {e}")
        return None


def figure_checks(llm, pdf: Path, doc: Document, checks: list, pid: str, paper_rel: str) -> int:
    """Adds c.figure_checks (and an issue when the figure contradicts the claim) to the claims that rest on a
    figure. Returns the number of model calls made. Does nothing without a model that reads images."""
    llm = getattr(llm, "referee", None) or llm  # figures are read by the stronger model when there is one
    if not llm or not getattr(llm, "vision", False) or Path(pdf).suffix.lower() != ".pdf":
        return 0
    caps = _figure_captions(doc)
    if not caps:
        return 0
    by_fig: dict[str, list] = {}
    for c in checks:
        texts = [c.claim] + [e.get("quote", "") for e in c.evidence]
        refs = set().union(*(figure_refs(t) for t in texts)) & caps.keys()
        for r in sorted(refs):
            by_fig.setdefault(r, []).append(c)
    calls = 0
    # the figures most claims rest on first
    for ref, cs in sorted(by_fig.items(), key=lambda kv: -len(kv[1]))[:MAX_FIGURES]:
        cap = caps[ref]
        png = _page_png(Path(pdf), cap.page)
        if not png:
            continue
        cs = cs[:MAX_CLAIMS]
        user = (f"Paper: {doc.title}\nFigure: {ref.title()} (on page {cap.page} of the image)\nCaption: {cap.text[:1200]}"
                "\n\nClaims:\n" + "\n".join(f"{c.n}. {c.claim}" for c in cs))
        try:
            r = llm.complete_json_images(FIGURE_SYSTEM, user, [png], max_tokens=1200)
            calls += 1
        except Exception as e:
            warn(f"figures: {ref} of {pid}: {type(e).__name__}: {str(e)[:120]}")
            continue
        items = r.get("checks", []) if isinstance(r, dict) else r if isinstance(r, list) else []
        by_n = {c.n: c for c in cs}
        for it in items:
            if not isinstance(it, dict):
                continue
            try:
                c = by_n.get(int(it.get("claim")))
            except (TypeError, ValueError):
                continue
            verdict = str(it.get("verdict", "")).strip().lower()
            if c is None or verdict not in ("supports", "contradicts", "unclear"):
                continue
            panel = str(it.get("panel") or "").strip()
            panel = panel if re.fullmatch(r"[A-Za-z]", panel) else ""  # a panel letter, nothing else
            seen = re.sub(r"\s+", " ", str(it.get("seen") or "")).strip()[:300]
            label = f"{ref.title()}{panel.upper()}"
            cite = f"[{pid} · {paper_rel} · p. {cap.page} · {label} (read from the image)]"
            c.figure_checks.append({"figure": label, "page": cap.page, "verdict": verdict, "seen": seen,
                                    "cite": cite})
            # a reading that differs from the claim is shown, never made an accusation on its own: values read
            # off a plot are approximate, and a misreading must not contradict a correct paper
    return calls


def image_b64(png: bytes) -> str:
    return base64.b64encode(png).decode("ascii")
