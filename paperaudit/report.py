"""Write the audit as JSON (machine-readable) and as a self-contained HTML page."""

from __future__ import annotations

import html
import json
from pathlib import Path

from .model import AuditReport, Verdict

_COLORS = {
    Verdict.SUPPORTED: ("#0f7b4b", "#e3f5ec"),
    Verdict.PARTIAL: ("#9a6200", "#fdf3dc"),
    Verdict.CONTRADICTED: ("#b42318", "#fde8e6"),
    Verdict.UNSUPPORTED: ("#5b5f6b", "#eceef2"),
    Verdict.EXTERNAL: ("#3d4fc4", "#e7eafb"),
}
_LABEL = {
    Verdict.SUPPORTED: "Supported",
    Verdict.PARTIAL: "Partial",
    Verdict.CONTRADICTED: "Contradicted",
    Verdict.UNSUPPORTED: "Unsupported",
    Verdict.EXTERNAL: "Cited only",
}


def evidence_snippets(rep: AuditReport, max_snippets: int = 400) -> dict[tuple[str, str], str]:
    """Crop of the PDF page around each quote, with the quote highlighted (base64 PNG).

    Keyed by (sentence_id, quote). Empty when the source is not a PDF.
    """
    src = Path(rep.source)
    if src.suffix.lower() != ".pdf" or not src.exists():
        return {}
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    import base64

    out: dict[tuple[str, str], str] = {}
    doc = fitz.open(str(src))
    for a in rep.audits:
        for e in a.evidence:
            if len(out) >= max_snippets or (e.sentence_id, e.quote) in out or not e.page:
                continue
            page = doc[e.page - 1]
            words = e.quote.split()
            pieces = [" ".join(words[i:i + 10]) for i in range(0, len(words), 10)] or [e.quote]
            quads = [q for piece in pieces for q in (page.search_for(piece, quads=True) or [])]
            if not quads:
                for n in (6, 4):
                    if len(words) >= n:
                        quads = page.search_for(" ".join(words[:n]), quads=True)
                        if quads:
                            break
            if not quads:
                continue
            rect = quads[0].rect
            for q in quads[1:]:
                if abs(q.rect.y0 - rect.y1) < 80:  # keep the crop around one passage
                    rect |= q.rect
            clip = fitz.Rect(page.rect.x0 + 20, rect.y0 - 28, page.rect.x1 - 20, rect.y1 + 28) & page.rect
            # highlight on a temporary copy: never touch the source file
            tmp = fitz.open()
            tmp.insert_pdf(doc, from_page=e.page - 1, to_page=e.page - 1)
            tp = tmp[0]
            for q in quads:
                if q.rect.intersects(clip):
                    tp.add_highlight_annot(q)
            pix = tp.get_pixmap(clip=clip, dpi=110, annots=True)
            out[(e.sentence_id, e.quote)] = base64.b64encode(pix.tobytes("png")).decode()
            tmp.close()
    doc.close()
    return out


def write_json(rep: AuditReport, path: str | Path) -> None:
    Path(path).write_text(json.dumps(rep.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")


def write_html(rep: AuditReport, path: str | Path, snippets: bool = True) -> None:
    e = html.escape
    st = rep.stats
    shots = evidence_snippets(rep) if snippets else {}

    def shot(x) -> str:
        b64 = shots.get((x.sentence_id, x.quote))
        return (f'<details><summary>page {x.page}</summary><img alt="page {x.page}" '
                f'src="data:image/png;base64,{b64}"></details>') if b64 else ""
    chips = "".join(
        f'<span class="chip" style="color:{_COLORS[v][0]};background:{_COLORS[v][1]}">'
        f'{_LABEL[v]} <b>{st["verdicts"].get(v.value, 0)}</b></span>' for v in Verdict)
    rows = []
    for a in rep.audits:
        fg, bg = _COLORS[a.verdict]
        ev = "".join(
            f'<li class="{x.role}"><span class="loc">p.{x.page} · {e(x.sentence_id)}'
            f'{" · " + e(x.kind) if x.kind != "text" else ""}</span>'
            f'<q>{e(x.quote)}</q>{shot(x)}</li>' for x in a.evidence) or '<li class="none">—</li>'
        cites = "".join(f"<li><span class=loc>[{e(r.label)}]</span> {e(r.text[:220])}</li>" for r in a.citations)
        issues = "".join(f"<li>{e(i)}</li>" for i in a.issues)
        rows.append(f"""
<article class="claim" data-v="{a.verdict.value}">
  <header>
    <span class="cid">{e(a.claim.id)}</span>
    <span class="badge" style="color:{fg};background:{bg}">{_LABEL[a.verdict]}</span>
    <span class="type">{e(a.claim.type.value)}</span>
    <span class="conf" title="confidence">{a.confidence:.0%}</span>
    <span class="src">{e(', '.join(a.claim.source_ids))}</span>
  </header>
  <p class="text">{e(a.claim.text)}</p>
  <p class="why">{e(a.rationale)}</p>
  <ul class="ev">{ev}</ul>
  {f'<ul class="refs">{cites}</ul>' if cites else ''}
  {f'<ul class="issues">{issues}</ul>' if issues else ''}
</article>""")
    filters = "".join(f'<button data-f="{v.value}">{_LABEL[v]}</button>' for v in Verdict)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evidence audit — {e(rep.title or rep.source)}</title>
<style>
:root{{--ink:#14161c;--mute:#5b5f6b;--line:#e3e5ea}}
*{{box-sizing:border-box}} body{{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:#f7f8fa}}
main{{max-width:980px;margin:0 auto;padding:32px 20px 80px}}
h1{{font-size:24px;margin:0 0 4px}} .meta{{color:var(--mute);font-size:13px;margin-bottom:18px}}
.kpis{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:120px}}
.kpi b{{display:block;font-size:22px}} .kpi span{{color:var(--mute);font-size:12px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}} .chip{{border-radius:99px;padding:3px 10px;font-size:13px}}
nav{{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 18px;position:sticky;top:0;background:#f7f8fa;padding:8px 0}}
nav button{{border:1px solid var(--line);background:#fff;border-radius:8px;padding:5px 11px;cursor:pointer;font:inherit;font-size:13px}}
nav button.on{{background:var(--ink);color:#fff;border-color:var(--ink)}}
.claim{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:12px}}
.claim header{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;font-size:12px;color:var(--mute)}}
.cid{{font-weight:700;color:var(--ink)}} .badge{{border-radius:6px;padding:2px 8px;font-weight:600}}
.src{{margin-left:auto;font-family:ui-monospace,Consolas,monospace}}
.text{{font-weight:600;margin:8px 0 4px}} .why{{color:var(--mute);margin:0 0 8px;font-size:14px}}
ul{{margin:6px 0;padding-left:0;list-style:none}}
.ev li{{border-left:3px solid #0f7b4b;padding:4px 10px;margin:6px 0;background:#fafbfc}}
.ev li.contradicts{{border-color:#b42318}} .ev li.context{{border-color:#9aa0ad}} .ev li.none{{border-color:var(--line);color:var(--mute)}}
.loc{{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mute);margin-right:8px}}
q{{quotes:"“" "”"}}
details summary{{cursor:pointer;font-size:12px;color:var(--mute);margin-top:4px}}
details img{{display:block;max-width:100%;margin-top:6px;border:1px solid var(--line);border-radius:6px}}
.refs li{{font-size:13px;color:#3d4fc4;padding:2px 0}}
.issues li{{font-size:13px;color:#9a6200;padding:2px 0}} .issues li::before{{content:"⚠ "}}
</style></head><body><main>
<h1>{e(rep.title or "Untitled paper")}</h1>
<div class="meta">{e(rep.source)} · judge: {e(rep.backend)}</div>
<div class="kpis">
  <div class="kpi"><b>{st['claims']}</b><span>claims</span></div>
  <div class="kpi"><b>{st['trace_rate']:.0%}</b><span>traced to evidence</span></div>
  <div class="kpi"><b>{st['claims_with_issues']}</b><span>with issues</span></div>
  <div class="kpi"><b>{st['pages']}</b><span>pages</span></div>
  <div class="kpi"><b>{st['references']}</b><span>references</span></div>
</div>
<div class="chips">{chips}</div>
<nav><button data-f="all" class="on">All</button>{filters}<button data-f="issues">With issues</button></nav>
{''.join(rows)}
</main>
<script>
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{{
  document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('on',x===b));
  const f=b.dataset.f;
  document.querySelectorAll('.claim').forEach(c=>{{
    c.style.display = f==='all' || c.dataset.v===f || (f==='issues' && c.querySelector('.issues')) ? '' : 'none';
  }});
}});
</script></body></html>"""
    Path(path).write_text(page, encoding="utf-8")
