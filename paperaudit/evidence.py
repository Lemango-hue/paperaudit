"""The evidence one click away: every citation of a dossier's HTML opens what it points at.

  * a sentence or quote of a PDF -> the page, rendered as an image, with the words marked in yellow
  * a data cell                  -> the rows around it, read again from the file, the cell marked
  * a column sum / a row count   -> the first rows of the file, the column (and the counted rows) marked

Nothing here decides anything: it only shows the reader where a citation leads. Page images go to
out/<paper>/evidence/ (JPEG); the marks are rectangles in page fractions, drawn over the image by the HTML.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

from .citecheck import _DATA_CELL, _DATA_COUNT, _DATA_SUM, _SENT, CODE_LINE, code_lines, norm

CITE = re.compile(r"\[(?:[^\[\]]|\[[^\[\]]*\])*·(?:[^\[\]]|\[[^\[\]]*\])*\]")  # a sheet / cell output may sit in [..] inside
_QUOTE_BEFORE = re.compile(r"“([^”]{3,})”\s*$")
ZOOM = 1.6
MAX_ROWS_AROUND = 3
MAX_COLS = 8


def _words(page) -> tuple[str, list[int], list]:
    """The page's words as one normalised string, the word index of each of its characters, and the words."""
    words = page.get_text("words")  # x0, y0, x1, y1, word, block, line, word_no
    s, owner = [], []
    for i, w in enumerate(words):
        n = norm(w[4])
        s.append(n)
        owner.extend([i] * len(n))
    return "".join(s), owner, words


def _merge(rects: list, W: float, H: float) -> list[list[float]]:
    """Word boxes merged into one box per line, as fractions of the page (x0, y0, x1, y1)."""
    lines: list[list[float]] = []
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (round(r[1]), r[0])):
        if lines and abs(lines[-1][1] - y0) < 3 and x0 - lines[-1][2] < 30:
            l = lines[-1]
            l[0], l[1], l[2], l[3] = min(l[0], x0), min(l[1], y0), max(l[2], x1), max(l[3], y1)
        else:
            lines.append([x0, y0, x1, y1])
    return [[round(a / W, 4), round(b / H, 4), round(c / W, 4), round(d / H, 4)] for a, b, c, d in lines]


def find_rects(page, text: str) -> list[list[float]]:
    """Where `text` is on the page: one rectangle per line, in page fractions ([] when it cannot be found)."""
    W, H = page.rect.width, page.rect.height
    flat, owner, words = _words(page)
    nq = norm(text)
    if not nq or not flat:
        return []
    if text.startswith("Table row") or " row — " in text[:40]:  # a table row: the line holding most of its cells
        cells = [c.split(": ", 1)[-1] for c in text.split(" — ", 1)[-1].split(" | ")]
        toks = {norm(w) for c in cells for w in c.split() if norm(w)}
        by_line: dict[tuple, list] = {}
        for w in words:
            if norm(w[4]) in toks:
                by_line.setdefault((w[5], w[6]), []).append(w)
        if not by_line:
            return []
        best = max(by_line.values(), key=len)
        y = sum(w[1] for w in best) / len(best)
        row = [w[:4] for w in words if abs(w[1] - y) < 3]
        return _merge(row, W, H)
    spans = []
    i = flat.find(nq)
    if i >= 0:
        spans.append((i, i + len(nq)))
    else:  # a sentence glued across a column break, or interrupted by a figure's labels: its pieces
        k = 0
        step = 40
        while k < len(nq):
            piece = nq[k:k + step]
            if len(piece) < 12:
                break
            j = flat.find(piece)
            if j >= 0:
                spans.append((j, j + len(piece)))
            k += step
        if sum(b - a for a, b in spans) < 0.5 * len(nq):
            return []
    idx = sorted({owner[c] for a, b in spans for c in range(a, min(b, len(owner)))})
    return _merge([words[x][:4] for x in idx], W, H)


class Evidence:
    """Collects the targets of the citations of one dossier; `annotate` marks the Markdown for md_to_html."""

    def __init__(self, folder: Path, dst: Path, doc=None, paper_rel: str = "paper.pdf"):
        self.folder, self.dst, self.doc, self.paper_rel = Path(folder), Path(dst), doc, paper_rel
        self.items: list[dict] = []
        self._pdfs: dict[str, object] = {}
        self._pages: set[tuple[str, int]] = set()
        self._sents = {s.id: s for s in getattr(doc, "sentences", None) or []}

    # ------------------------------------------------------------------ targets
    def _pdf(self, file: str):
        if file not in self._pdfs:
            import pymupdf

            p = self.folder / file
            self._pdfs[file] = pymupdf.open(str(p)) if p.exists() and p.suffix.lower() == ".pdf" else None
        return self._pdfs[file]

    def _page_image(self, file: str, pno: int) -> str:
        name = f"{re.sub(r'[^A-Za-z0-9]+', '_', Path(file).stem)}_p{pno}.jpg"
        if (file, pno) not in self._pages:
            import pymupdf

            d = self._pdf(file)
            (self.dst / "evidence").mkdir(parents=True, exist_ok=True)
            pix = d[pno - 1].get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM))
            pix.save(str(self.dst / "evidence" / name), jpg_quality=72)
            self._pages.add((file, pno))
        return f"evidence/{name}"

    def _sentence_target(self, m: re.Match, quote: str) -> dict | None:
        file, pno, sid = m["file"].strip(), int(m["page"]), m["sid"]
        d = self._pdf(file)
        if d is None or not 1 <= pno <= len(d):
            return None
        text = quote
        s = self._sents.get(sid) if file == self.paper_rel else None
        if not text and s is not None:
            text = s.text
        page = d[pno - 1]
        rects = find_rects(page, text) if text else []
        if not rects and s is not None and s.bbox and s.page == pno:  # the block that holds the sentence
            x0, y0, x1, y1 = s.bbox
            W, H = page.rect.width, page.rect.height
            rects = [[round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)]]
        return {"kind": "page", "img": self._page_image(file, pno), "rects": rects,
                "where": f"{file} · page {pno}", "text": text[:400]}

    def _table(self, file: str, sheet: str | None):
        from .citecheck import _table

        try:
            return _table(self.folder, file.strip(), sheet)
        except Exception:
            return None

    def _rows_html(self, t, rows: list[int], col: int | None, mark_rows: set[int] = frozenset()) -> str:
        cols = list(range(len(t.header)))
        if len(cols) > MAX_COLS:  # the label column, then the columns around the cited one
            c = col or 0
            lo = max(1, min(c - MAX_COLS // 2, len(cols) - MAX_COLS + 1))
            cols = [0] + [j for j in range(lo, lo + MAX_COLS - 1) if j < len(cols) and j != 0]
        head = "<tr><th>row</th>" + "".join(
            f"<th{' class=hl' if j == col else ''}>{html.escape(str(t.header[j]))}</th>" for j in cols) + "</tr>"
        body = []
        for i in rows:
            r = t.rows[i]
            cells = []
            for j in cols:
                v = r[j] if j < len(r) else ""
                v = "" if v is None else (f"{v:g}" if isinstance(v, float) else str(v))
                hit = (j == col and (i in mark_rows or not mark_rows))
                cells.append(f"<td{' class=hl' if hit else ''}>{html.escape(v[:40])}</td>")
            body.append(f"<tr{' class=hlrow' if i in mark_rows else ''}><td>{t.row_numbers[i]}</td>"
                        + "".join(cells) + "</tr>")
        return f"<table class=ev>{head}{''.join(body)}</table>"

    def _code_target(self, cite: str) -> dict | None:
        m = CODE_LINE.search(cite)
        if not m:
            return None
        lines = code_lines(self.folder, m["file"].strip())
        n = int(m["line"])
        if not lines or not 1 <= n <= len(lines):
            return None
        rows = range(max(1, n - 6), min(len(lines), n + 6) + 1)
        body = "".join(f"<tr{' class=hlrow' if i == n else ''}><td>{i}</td><td{' class=hl' if i == n else ''}>"
                       f"{html.escape(lines[i - 1][:160])}</td></tr>" for i in rows)
        return {"kind": "table", "where": f"{m['file'].strip()}, line {n}",
                "html": f"<table class=ev><tr><th>line</th><th>code</th></tr>{body}</table>"}

    def _data_target(self, cite: str) -> dict | None:
        code = self._code_target(cite)
        if code:
            return code
        m = _DATA_CELL.search(cite)
        if m:
            t = self._table(m["file"], m["sheet"])
            if t is None or m["col"] not in t.header or int(m["row"]) not in t.row_numbers:
                return None
            i, j = t.row_numbers.index(int(m["row"])), t.header.index(m["col"])
            rows = list(range(max(0, i - MAX_ROWS_AROUND), min(len(t.rows), i + MAX_ROWS_AROUND + 1)))
            return {"kind": "table", "where": f"{t.id}, row {m['row']}, column '{m['col']}'",
                    "html": self._rows_html(t, rows, j, {i})}
        m = _DATA_SUM.search(cite) or _DATA_COUNT.search(cite)
        if m:
            t = self._table(m["file"], m["sheet"])
            if t is None or m["col"] not in t.header:
                return None
            j = t.header.index(m["col"])
            if "val" in m.groupdict() and m.groupdict().get("val") is not None:
                hit = [i for i, r in enumerate(t.rows) if j < len(r) and str(r[j]).strip() == m["val"]]
                rows = hit[:8]
                what = f"{len(hit)} rows with {m['col']} = '{m['val']}' (first {len(rows)} shown)"
                return {"kind": "table", "where": f"{t.id}: {what}", "html": self._rows_html(t, rows, j, set(rows))}
            rows = list(range(min(8, len(t.rows))))
            return {"kind": "table", "where": f"{t.id}, column '{m['col']}' ({len(t.rows)} rows; first {len(rows)} shown)",
                    "html": self._rows_html(t, rows, j)}
        return None

    def target(self, cite: str, quote: str = "") -> int | None:
        try:
            m = _SENT.search(cite)
            item = self._sentence_target(m, quote) if m else self._data_target(cite)
        except Exception:
            item = None
        if not item:
            return None
        item["cite"] = cite
        self.items.append(item)
        return len(self.items) - 1

    # ------------------------------------------------------------------ Markdown
    def annotate(self, md: str) -> str:
        """Each citation that leads somewhere gets a marker ⟦ev:N⟧ right after it (read by html.md_to_html)."""
        out = []
        for line in md.splitlines():
            parts, last = [], 0
            for m in CITE.finditer(line):
                before = line[last:m.start()]
                q = _QUOTE_BEFORE.search(line[:m.start()].rstrip())
                n = self.target(m.group(0), q.group(1) if q else "")
                parts.append(before + m.group(0) + (f"⟦ev:{n}⟧" if n is not None else ""))
                last = m.end()
            out.append("".join(parts) + line[last:])
        for d in self._pdfs.values():
            if d is not None:
                d.close()
        self._pdfs.clear()
        return "\n".join(out)
