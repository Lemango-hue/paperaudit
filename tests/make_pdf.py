"""Render tests/fixtures/sample_paper.md as a two-column PDF (headers, footers, a table) for ingestion tests."""

import re
import sys
from pathlib import Path

import pymupdf as fitz

SRC = Path(__file__).parent / "fixtures" / "sample_paper.md"
DST = Path(__file__).parent / "fixtures" / "sample_paper.pdf"


def main() -> None:
    md = SRC.read_text(encoding="utf-8")
    doc = fitz.open()
    W, H, M, GAP = 612, 792, 50, 20
    colw = (W - 2 * M - GAP) / 2
    page = None
    col, y = 0, 0.0

    def new_page():
        nonlocal page, col, y
        page = doc.new_page(width=W, height=H)
        page.insert_text((M, 30), "Journal of Caribbean Health Research · Preprint", fontsize=8, fontname="helv")
        page.insert_text((W / 2, H - 25), str(doc.page_count), fontsize=8, fontname="helv")
        col, y = 0, 60.0

    def put(text, size=9.5, font="tiro", gap=6):
        nonlocal col, y
        x = M + col * (colw + GAP)
        lines = max(1, int(fitz.get_text_length(text, fontname=font, fontsize=size) / (colw - 4)) + 1)
        need = lines * size * 1.35 + 4
        if y + need > H - 50:
            if col == 0:
                col, y = 1, 60.0
            else:
                new_page()
            x = M + col * (colw + GAP)
        rect = fitz.Rect(x, y, x + colw, y + need + size)
        rc = page.insert_textbox(rect, text, fontsize=size, fontname=font)
        used = need + size + (rc if rc < 0 else 0)
        y += need + gap

    new_page()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", md) if b.strip()]
    for b in blocks:
        if b.startswith("# "):
            page.insert_textbox(fitz.Rect(M, 45, W - M, 100), b[2:], fontsize=15, fontname="hebo", align=1)
            y = 105.0
            continue
        if b.startswith("## "):
            put(b[3:], size=11.5, font="hebo", gap=3)
            continue
        if b.startswith("|"):
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in b.splitlines()
                    if not re.fullmatch(r"\|[\s:|-]+\|?", r.strip())]
            rh, ncol = 14, len(rows[0])
            if y + rh * len(rows) > H - 50:
                if col == 0:
                    col, y = 1, 60.0
                else:
                    new_page()
            x0 = M + col * (colw + GAP)
            cw = colw / ncol
            for i, r in enumerate(rows):
                for j, c in enumerate(r):
                    cell = fitz.Rect(x0 + j * cw, y + i * rh, x0 + (j + 1) * cw, y + (i + 1) * rh)
                    page.draw_rect(cell, color=(0, 0, 0), width=0.5)
                    page.insert_text((cell.x0 + 2, cell.y1 - 4), c.replace("≥", ">="), fontsize=7.5, fontname="helv")
            y += rh * len(rows) + 8
            continue
        if b.startswith("[1]"):
            for ln in b.splitlines():
                put(ln, size=8, gap=2)
            continue
        put(b)
    doc.save(DST)
    print(DST, doc.page_count, "pages")


if __name__ == "__main__":
    sys.exit(main())
