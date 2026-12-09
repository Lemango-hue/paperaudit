"""Turn a paper (PDF, Markdown or plain text) into a Document of addressable sentences.

Handles what usually breaks naive extraction of scientific PDFs:
two-column layout, running headers/footers, hyphenated line breaks,
section headings, figure/table captions, tables, citation markers and
the bibliography.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from .model import Document, Kind, Reference, Sentence

# ----------------------------------------------------------------- sentences

_ABBREV = (
    "e.g", "i.e", "et al", "etc", "vs", "cf", "fig", "figs", "eq", "eqs", "ref", "refs",
    "approx", "no", "nos", "vol", "pp", "dr", "mr", "ms", "prof", "sec", "tab", "resp",
    "ca", "st", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct",
    "nov", "dec", "inc", "ltd", "co", "suppl", "min", "max", "approx", "s.d", "s.e", "sd",
)
_ABBREV_RE = re.compile(r"(?:\b(?:" + "|".join(re.escape(a) for a in _ABBREV) + r")|\b[A-Z])\.$", re.I)


def split_sentences(text: str) -> list[str]:
    """Sentence splitter tuned for scientific prose (abbreviations, decimals, initials)."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    out: list[str] = []
    start = 0
    # also "worldwide.1 Fortunately" / "risk.3-5 Type": a superscript reference number after the full stop
    for m in re.finditer(r"(?:[.!?](?:[\"')\]]+)?|(?<=[a-z)\]])[.!?]\d{1,3}(?:[,–-]\d{1,3})*)\s+(?=[A-Z0-9(\[\"'])",
                         text):
        end = m.end()
        candidate = text[start:m.start() + 1].strip()
        if _ABBREV_RE.search(candidate) or len(candidate) < 25:
            continue  # abbreviation or too short to be a sentence: keep going
        out.append(text[start:end].strip())
        start = end
    tail = text[start:].strip()
    if tail:
        if out and re.fullmatch(r"[A-Z]", tail):
            pass  # a drop capital ("... of the patients. T" + "he next paragraph"): not part of the sentence
        elif out and len(tail) < 25:
            out[-1] = out[-1] + " " + tail
        else:
            out.append(tail)
    return out


# ----------------------------------------------------------------- headings

_SECTION_WORDS = (
    "abstract", "introduction", "background", "related work", "method", "methods",
    "materials and methods", "methodology", "experimental", "experiments", "experimental setup",
    "results", "results and discussion", "discussion", "conclusion", "conclusions",
    "limitations", "acknowledgments", "acknowledgements", "references", "bibliography",
    "appendix", "supplementary", "data availability", "evaluation", "analysis",
    "study design", "participants", "statistical analysis", "findings", "summary",
)
_NUMBERED_HEADING = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.|[A-H]\.)\s+[A-Z][^.!?]{1,80}$")
_REF_HEADINGS = ("references", "bibliography", "literature cited", "works cited")

_CAPTION_RE = re.compile(r"^(fig(?:ure)?|table|tab)\.?\s*(s?\d+[a-z]?)\b", re.I)
_ED_CAPTION_RE = re.compile(r"^extended data (?:fig(?:ure)?|table)\.?\s*\d+\b", re.I)


def canonical_section(name: str, current: str = "front matter") -> str:
    """Map a heading to a canonical section; unknown (sub)headings keep the current section."""
    n = re.sub(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.|[A-H]\.)\s+", "", name).strip().lower()
    n = re.sub(r"[^a-z ]", "", n).strip()
    if re.fullmatch(r"[a-z]+ [a-z]+", n) and n.replace(" ", "") in ("abstract", "methods", "results", "discussion",
                                                                     "conclusions", "conclusion", "references"):
        n = n.replace(" ", "")  # letter-spaced headings: "Abstr act", "Dis cussion"
    if n in ("main", "main text"):
        return "body"
    for key, canon in (
        ("reporting summary", "appendix"), ("supplementary material", "appendix"), ("abstract", "abstract"), ("introduc", "introduction"), ("background", "introduction"),
        ("related work", "related work"), ("method", "methods"), ("material", "methods"),
        ("experimental setup", "methods"), ("experimental design", "methods"), ("study design", "methods"), ("participant", "methods"), ("study design", "methods"),
        ("statistical", "methods"), ("result", "results"), ("finding", "results"),
        ("evaluation", "results"), ("experiment", "results"), ("discussion", "discussion"),
        ("limitation", "discussion"), ("conclu", "conclusion"), ("summary", "conclusion"),
        ("reference", "references"), ("bibliograph", "references"), ("literature cited", "references"),
        ("acknowledg", "acknowledgments"), ("appendix", "appendix"), ("supplement", "appendix"),
        ("supporting information", "appendix"), ("supplementary", "appendix"),
        ("data availability", "acknowledgments"), ("code availability", "acknowledgments"),
        ("author contribution", "acknowledgments"), ("competing interest", "acknowledgments"),
        ("conflict of interest", "acknowledgments"), ("funding", "acknowledgments"),
        ("ethics", "acknowledgments"), ("declaration", "acknowledgments"),
        ("simulation", "results"), ("application", "results"), ("numerical", "results"),
        ("empirical", "results"), ("case stud", "results"), ("benchmark", "results"),
        ("ablation", "results"),
    ):
        if n.startswith(key) or key in n:
            return canon
    return current


ABSTRACT_MAX_WORDS = 450


def next_section(heading: str, current: str, abstract_words: int, page: int = 1) -> str:
    """Section after a heading, aware of structured abstracts ('Background / Methods / Results /
    Conclusions' inside the abstract must stay 'abstract': they summarise, they are not the evidence)."""
    low = heading.strip().lower()
    if re.match(r"^(author summary|significance|highlights|key points|plain language summary)", low):
        return "abstract"
    new = canonical_section(heading, current)
    numbered = bool(re.match(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s", heading.strip()))
    if current == "front matter" and new not in ("abstract", "introduction", "body") and page <= 1:
        return current  # title lines ("... An Application to ...") are not section headings
    if (current == "introduction" and canonical_section(heading, "?") == "?"
            and not re.match(r"^\d+\.\d", heading.strip())):
        return "body"  # an unknown top-level heading after the introduction starts the paper's own work
    if (current == "abstract" and abstract_words <= ABSTRACT_MAX_WORDS and not numbered
            and new in ("introduction", "methods", "results", "conclusion", "discussion")
            and not low.startswith("introduction")):
        return "abstract"
    return new


def alpha_ratio(t: str) -> float:
    return sum(ch.isalpha() for ch in t) / max(1, len(t))


_METADATA = re.compile(
    r"^\s*(?:citation|editor|academic editor|received|accepted|published|copyright|©|funding|"
    r"competing interests|conflicts? of interest|data availability|open access|keywords?|key words|"
    r"\*?\s*corresponding author|e-?mail|orcid|doi\s*:|https?://doi|arxiv:|preprint|license|"
    r"this is an open access article|peer review|supporting information|proceedings of|"
    r"the publication costs of this article|this article must therefore|address reprint requests|"
    r"from the (?:[\w,.()'-]+ ){0,8}(?:division|department|institute|center|unit)|"
    r"to whom correspondence|correspondence (?:to|should be))\b\s*[:.]?", re.I)


def block_kind(text: str, lines: list[str]) -> Kind:
    """Tell prose from equations, figure labels and stray headings."""
    words = text.split()
    if alpha_ratio(text) < 0.5 or _METADATA.match(text):
        return Kind.FRAGMENT
    if len(lines) >= 3 and sum(len(ln) for ln in lines) / len(lines) < 22:
        return Kind.FRAGMENT  # many tiny lines: text drawn inside a figure or a math display
    if len(words) <= 8 and not re.search(r"[.!?:;]$", text):
        if alpha_ratio(text) > 0.75 and text[:1].isupper():
            return Kind.HEADING  # unnumbered sub-heading: keeps the current section
        return Kind.FRAGMENT
    return Kind.TEXT


def looks_like_heading(line: str, size: float, body_size: float, bold: bool,
                       next_size: float | None = None) -> bool:
    """next_size: size of the following line of the same block (None if it is the last line).
    A line set in the same size as the prose right under it is that prose, not its heading
    (journals with two body sizes, e.g. main text 9.4 pt over 8 pt methods)."""
    s = line.strip()
    if len(s) <= 2:
        return False  # a drop cap ("T" of "Type 2 diabetes ...") is the first letter of the text
    if not s or len(s) > 90 or s.endswith((".", ",", ";", ":")) and not _NUMBERED_HEADING.match(s):
        return False
    low = re.sub(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+", "", s).lower().strip(" :")
    if low in _SECTION_WORDS:
        return True
    if _NUMBERED_HEADING.match(s) and (bold or size > body_size * 1.05) and len(s.split()) <= 10:
        return True
    if (size > body_size * 1.15 and len(s.split()) <= 10 and not _CAPTION_RE.match(s)
            and (next_size is None or next_size < size * 0.95 or bold)):
        return True
    return False


# ----------------------------------------------------------------- citations

_NUM_CIT = re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]")
_AUTHOR_YEAR = re.compile(
    r"\(([A-Z][A-Za-z'\-]+(?:\s+(?:et al\.?|and|&)\s*[A-Z]?[A-Za-z'\-]*)?,?\s+(?:19|20)\d{2}[a-z]?"
    r"(?:\s*;\s*[A-Z][A-Za-z'\-]+(?:\s+(?:et al\.?|and|&)\s*[A-Z]?[A-Za-z'\-]*)?,?\s+(?:19|20)\d{2}[a-z]?)*)\)"
)


def numeric_citations(text: str) -> list[str]:
    nums: list[str] = []
    for m in _NUM_CIT.finditer(text):
        for part in re.split(r"\s*,\s*", m.group(1)):
            if re.search(r"[-–]", part):
                a, b = re.split(r"\s*[-–]\s*", part)
                if a.isdigit() and b.isdigit() and 0 < int(b) - int(a) < 40:
                    nums += [str(i) for i in range(int(a), int(b) + 1)]
            elif part.strip().isdigit():
                nums.append(part.strip())
    return nums


_NAME = r"(?:(?:van|von|de|del|der|da|di|le|la)\s+)?[A-ZÀ-ÖØ-Þ][\w'’\-]+"
_ANY_AUTHOR_YEAR = re.compile(
    rf"({_NAME})(?:\s+et\s+al\.?|\s+(?:and|&)\s+{_NAME}|(?:,\s*{_NAME})*,?\s+(?:and|&)\s+{_NAME})?"
    r",?\s*[\(\[]?\s*((?:19|20)\d{2})[a-z]?\b"
)


def author_year_citations(text: str) -> list[str]:
    """Every 'Name (2018)', 'Name et al., 2019', '[Name et al., 2025]', 'Name and Other 2020' in a sentence.

    Over-matches on purpose: only pairs that also exist in the bibliography are kept by link_citations.
    """
    return [f"{m.group(1)} {m.group(2)}" for m in _ANY_AUTHOR_YEAR.finditer(text)]


def first_author_key(ref_text: str) -> tuple[str, str] | None:
    """('smith', '2019') from 'Smith J, Doe A (2019) ...' or 'John Smith, Ann Doe. ... 2019'."""
    t = re.sub(r"^\s*(?:\[\d+\]|\d+\.)\s*", "", ref_text).strip()
    y = re.search(r"\b((?:19|20)\d{2})[a-z]?\b", t)
    if not y:
        return None
    first = re.split(r",|\.\s|\s(?:and|&)\s", t, maxsplit=1)[0].strip()
    words = [w for w in re.findall(r"[^\W\d_][\w'’\-]*", first) if len(w) > 1 or w.isupper() is False]
    if not words:
        return None
    # "Smith J" / "Smith, J." -> first word ; "John Smith" -> last word
    if len(words) >= 2 and len(words[-1]) <= 2 and words[-1].isupper():
        surname = words[0]
    elif len(words) == 1:
        surname = words[0]
    else:
        surname = words[-1]
    return surname.lower(), y.group(1)


# ----------------------------------------------------------------- PDF

def _clean_line(t: str) -> str:
    t = t.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("‐", "-")
    return re.sub(r"\s+", " ", t).strip()


def _join_lines(lines: list[str]) -> str:
    out = ""
    for ln in lines:
        if not out:
            out = ln
        elif out.endswith("-") and ln[:1].islower():
            out = out[:-1] + ln  # de-hyphenate "signifi-\ncant"
        elif len(out) == 1 and out.isupper() and ln[:1].islower():
            out += ln  # drop cap: "T" + "ype 2 diabetes" -> "Type 2 diabetes"
        else:
            out += " " + ln
    return out


def _repeated_lines(pages_lines: list[list[str]]) -> set[str]:
    """Running headers/footers: short lines that repeat on many pages (digits normalised)."""
    if len(pages_lines) < 3:
        return set()
    c: Counter[str] = Counter()
    for lines in pages_lines:
        c.update({re.sub(r"\d+", "#", ln) for ln in lines if len(ln) < 120})
    limit = max(3, int(len(pages_lines) * 0.5))
    return {k for k, v in c.items() if v >= limit}


def reading_order(blocks: list, page_width: float) -> list:
    """Order text blocks the way a person reads a 1- or 2-column page.

    Full-width blocks (title, wide figures, captions spanning both columns) cut the
    page into bands; inside each band the left column is read before the right one.
    """
    mid = page_width / 2
    def is_full(bb):
        return bb[0] < mid - 20 and bb[2] > mid + 20
    blocks = sorted(blocks, key=lambda b: (b[0][1], b[0][0]))
    ordered, band = [], []

    def flush():
        left = [b for b in band if (b[0][0] + b[0][2]) / 2 < mid]
        right = [b for b in band if (b[0][0] + b[0][2]) / 2 >= mid]
        ordered.extend(sorted(left, key=lambda b: b[0][1]) + sorted(right, key=lambda b: b[0][1]))
        band.clear()

    for b in blocks:
        if is_full(b[0]):
            flush()
            ordered.append(b)
        else:
            band.append(b)
    flush()
    return ordered


_TABLE_LABEL = re.compile(r"^(?:table|tab\.?)\s*(s?\d+[a-z]?)", re.I)


def _nearest_table_label(bbox, blocks) -> str:
    """Name a table after the closest 'Table N' caption on the same page."""
    best, dist = "", 1e9
    for bb, lines in blocks:
        if not isinstance(lines, list) or not lines:
            continue
        m = _TABLE_LABEL.match(lines[0][0])
        if m:
            d = min(abs(bb[3] - bbox[1]), abs(bb[1] - bbox[3]))
            if d < dist:
                best, dist = f"Table {m.group(1)}", d
    return best


def figure_refs(text: str) -> set[str]:
    """Internal cross-references in a sentence: {'table 2', 'figure 3'}."""
    out = set()
    # "Supplementary Table 2" is table S2, never the main Table 2
    for m in re.finditer(r"\b(supplementary\s+)?(fig(?:ure)?s?|tables?|tab)\.?\s*(s?\d+)", text, re.I):
        kind = "table" if m.group(2).lower().startswith("tab") else "figure"
        num = m.group(3).lower()
        out.add(f"{kind} {'s' + num if m.group(1) and not num.startswith('s') else num}")
    return out


def label_of(sentence_text: str) -> str:
    m = re.match(r"^(fig(?:ure)?|table|tab)\.?\s*(s?\d+)", sentence_text, re.I)
    if not m:
        return ""
    kind = "table" if m.group(1).lower().startswith("tab") else "figure"
    return f"{kind} {m.group(2).lower()}"


def _page_chars(page, fitz) -> list:
    """Every character of the page once: (line key, char, bbox)."""
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for li, ln in enumerate(b.get("lines", [])):
            key = (b.get("number"), li)
            for sp in ln["spans"]:
                for ch in sp["chars"]:
                    out.append((key, ch["c"], fitz.Rect(ch["bbox"])))
    return out


def _cell_text(chars: list, rect) -> str:
    """Characters inside a table cell, lines joined by newlines (what page.get_textbox(rect) returns)."""
    parts, last = [], None
    for key, c, bb in chars:
        if bb.is_empty:  # ligature halves and combining marks have no area: place them by their origin
            if not (rect.x0 <= bb.x0 <= rect.x1 and rect.y0 <= bb.y0 <= rect.y1):
                continue
        elif not bb.intersects(rect):
            continue
        if last is not None and key != last:
            parts.append("\n")
        parts.append(c)
        last = key
    return "".join(parts)


def load_pdf(path: str | Path) -> Document:
    try:
        import pymupdf as fitz
    except ImportError:  # older PyMuPDF
        import fitz

    doc = fitz.open(str(path))
    scanned_pages = 0
    title = (doc.metadata or {}).get("title") or ""

    # pass 1: collect lines with font info, and table regions
    raw_pages = []
    sizes: Counter[float] = Counter()
    for pno, page in enumerate(doc, start=1):
        tables = []
        try:
            found = page.find_tables().tables
            chars = _page_chars(page, fitz) if found else []
            for t in found:
                # read each cell by its own box: more faithful than extract() for numbers like "71.1"
                # (same text as page.get_textbox(cell), from one pass over the page's characters)
                tb = fitz.Rect(t.bbox)
                local = [ch for ch in chars if ch[2].intersects(tb) or (ch[2].is_empty and tb.contains(ch[2].tl))]
                rows = []
                for r in t.rows:
                    rows.append([_clean_line(_cell_text(local, fitz.Rect(c))) if c else "" for c in r.cells])
                if len(rows) >= 2 and max(len(r) for r in rows) >= 2:
                    tables.append((fitz.Rect(t.bbox), rows))
        except Exception:
            pass
        blocks = []
        d = page.get_text("dict")
        if not page.get_text("text").strip() and page.get_images():
            # scanned page: try OCR (needs Tesseract installed); otherwise it stays empty
            try:
                tp = page.get_textpage_ocr(dpi=200, full=True)
                d = page.get_text("dict", textpage=tp)
            except Exception:
                scanned_pages += 1
        for b in d.get("blocks", []):
            if b.get("type") != 0:
                continue
            rect = fitz.Rect(b["bbox"])
            if any(rect.intersects(tr) and (rect & tr).get_area() > 0.6 * rect.get_area() for tr, _ in tables):
                continue  # text already captured by the table extractor
            lines = []
            for ln in b.get("lines", []):
                text = _clean_line("".join(sp["text"] for sp in ln["spans"]))
                if not text:
                    continue
                size = max(sp["size"] for sp in ln["spans"])
                bold = any(sp["flags"] & 16 or "Bold" in sp.get("font", "") for sp in ln["spans"])
                sizes[round(size, 1)] += len(text)
                lines.append((text, size, bold))
            if lines:
                blocks.append((tuple(b["bbox"]), lines))
        for tr, rows in tables:  # tables join the reading order as blocks of their own
            blocks.append((tuple(tr), {"table": rows}))
        raw_pages.append((pno, reading_order(blocks, page.rect.width)))

    body_size = sizes.most_common(1)[0][0] if sizes else 10.0
    repeated = _repeated_lines([[t for _, ls in blks if isinstance(ls, list) for t, _, _ in ls]
                                for _, blks in raw_pages])

    if not title and raw_pages:
        # largest text on page 1 is usually the title
        cands = [(t, s) for _, ls in raw_pages[0][1] if isinstance(ls, list) for t, s, _ in ls]
        if cands:
            title = max(cands, key=lambda x: x[1])[0]

    sentences: list[Sentence] = []
    references_text: list[str] = []
    section = "front matter"
    in_refs = False
    abstract_words = 0
    after_heading, last_closed = False, True

    for pno, blocks in raw_pages:
        n = 0
        if section == "abstract" and abstract_words >= 120 and pno > 1:
            section = "introduction"  # a full abstract does not run onto the next page: this is the paper's text

        def add(text: str, kind: Kind, bbox=None):
            nonlocal n
            n += 1
            sentences.append(Sentence(id=f"p{pno}.s{n}", text=text, page=pno, section=section,
                                      kind=kind, bbox=bbox))

        for bbox, lines in blocks:
            if isinstance(lines, dict):
                rows = lines["table"]
                label = _nearest_table_label(bbox, blocks)
                header = rows[0]
                for r in rows[1:]:
                    cells = [f"{h}: {c}" if h else c for h, c in zip(header, r) if c]
                    if cells:
                        add(f"{label or 'Table'} row — " + " | ".join(cells), Kind.TABLE, bbox)
                continue
            lines = [(t, s, b) for t, s, b in lines
                     if re.sub(r"\d+", "#", t) not in repeated and not re.fullmatch(r"\d{1,4}", t)]
            if not lines:
                continue
            # headings may sit as the first line of a block
            while lines and looks_like_heading(lines[0][0], lines[0][1], body_size, lines[0][2],
                                               lines[1][1] if len(lines) > 1 else None):
                heading = lines[0][0]
                section = next_section(heading, section, abstract_words, pno)
                in_refs = section == "references"
                add(heading, Kind.HEADING, bbox)
                after_heading = True
                lines = lines[1:]
            if not lines:
                continue
            text = _join_lines([t for t, _, _ in lines])
            if in_refs:
                references_text.append((bbox, text))
                continue
            if section == "front matter" and re.match(r"^abstract\b", text, re.I):
                section = "abstract"
                text = re.sub(r"^abstract[\s.:—-]*", "", text, flags=re.I)
            elif section == "abstract" and abstract_words > ABSTRACT_MAX_WORDS:
                section = "body"  # no heading after the abstract: what follows is the paper itself
            elif (section == "abstract" and abstract_words >= 120 and not after_heading and last_closed
                  and text[:1].isupper() and len(text.split()) >= 25):
                section = "introduction"  # a new paragraph after a full abstract, with no heading (PNAS, Science)
            if section == "front matter" and pno > 1:
                section = "body"  # past the title page with no heading seen: the paper's own text
            if _CAPTION_RE.match(text) or _ED_CAPTION_RE.match(text):
                # keep a caption whole: it is one unit of evidence. Legends printed after the acknowledgements
                # (Extended Data) are legends, not acknowledgements
                kept = section
                if section in ("acknowledgments", "references") or _ED_CAPTION_RE.match(text):
                    section = "figure legend"
                add(text, Kind.CAPTION, bbox)
                section = kept
                continue
            kind = block_kind(text, [t for t, _, _ in lines])
            if kind == Kind.HEADING and canonical_section(text, "?") != "?":
                section = next_section(text, section, abstract_words, pno)  # a short block that names a section
                in_refs = section == "references"
            if kind != Kind.TEXT:
                add(text, kind, bbox)
                continue
            for s in split_sentences(text):
                add(s, Kind.FRAGMENT if alpha_ratio(s) < 0.5 else Kind.TEXT, bbox)
            if section == "abstract":
                abstract_words += len(text.split())
            after_heading = False
            last_closed = bool(re.search(r"[.!?)\]]\s*$", text))

    if scanned_pages:
        import sys
        print(f"[paperaudit] {Path(path).name}: {scanned_pages} page(s) are scanned images with no text layer "
              "and OCR is unavailable (install Tesseract to read them).", file=sys.stderr)
    sentences = join_broken_sentences(sentences)
    references = parse_references(references_text)
    link_citations(sentences, references)
    _infer_abstract(sentences)
    _drop_publisher_pages(sentences)
    out = Document(title=title.strip(), source=str(path), sentences=sentences, references=references)
    out.scanned_pages = scanned_pages  # pages that are images with no text layer and no OCR
    out.page_count = len(raw_pages)
    return out


_STAMP = re.compile(r"^arXiv:\d{4}\.\d{4,5}(?:v\d+)?\s*\[")
_OPEN_END = re.compile(r"[^.!?:;)\]\"”]$")


def join_broken_sentences(sentences: list[Sentence]) -> list[Sentence]:
    """A sentence cut by a column, page or block break ("we establish the consis-" / "tency of ...")
    is glued back, skipping an arXiv side stamp or a page number caught in between."""
    out: list[Sentence] = []
    gap: list[Sentence] = []
    for s in sentences:
        prev = out[-1] if out else None
        if (prev is not None and len(prev.text.strip()) == 1 and prev.text.strip().isupper()
                and s.kind == Kind.TEXT and s.text[:1].islower()):
            prev.text, prev.kind = prev.text.strip() + s.text, Kind.TEXT  # drop cap set as its own block
            continue
        if s.kind != Kind.TEXT and (_STAMP.match(s.text) or re.fullmatch(r"\d{1,3}", s.text.strip()))                 and prev is not None and prev.kind == Kind.TEXT and _OPEN_END.search(prev.text):
            gap.append(s)
            continue
        if (prev is not None and s.kind == Kind.TEXT and prev.kind == Kind.TEXT and prev.section == s.section
                and _OPEN_END.search(prev.text) and re.match(r"[a-z0-9(“]", s.text)
                and len(prev.text.split()) >= 3):
            if prev.text.endswith("-") and s.text[:1].islower():
                prev.text = prev.text[:-1] + s.text
            else:
                prev.text = prev.text + " " + s.text
            continue
        out.extend(gap)
        gap = []
        out.append(s)
    out.extend(gap)
    return out


def _infer_abstract(sentences: list[Sentence]) -> None:
    """No 'Abstract' heading: the abstract is the topmost block of prose on the title page that starts a
    sentence and is not the author list or the affiliations (Science / Nature layouts set it apart by
    font, not by a heading). Prose after it on that page opens the paper."""
    if any(s.section == "abstract" for s in sentences):
        return
    first = [s for s in sentences if s.page == 1 and s.section == "front matter"]
    blocks: dict = {}
    for s in first:
        if s.kind == Kind.TEXT and s.bbox:
            blocks.setdefault(s.bbox, []).append(s)
    cands = []
    for bbox, ss in blocks.items():
        text = " ".join(s.text for s in ss)
        if (len(text.split()) >= 50 and re.match(r"[A-Z]", text) and not _AUTHOR_LIST.search(text)
                and not _AFFILIATION.search(text)):
            cands.append((bbox[1], bbox[0], bbox, ss))
    # the abstract sits under the author list, in the same column
    authors = [s.bbox for s in first if s.bbox and _AUTHOR_LIST.search(s.text)]
    if authors and cands:
        bottom = max(b[3] for b in authors)
        left, right = min(b[0] for b in authors), max(b[2] for b in authors)
        under = [c for c in cands if c[2][1] >= bottom - 2 and c[2][0] < right and c[2][2] > left]
        cands = under or cands
    if cands:
        top = min(c[0] for c in cands)  # same line (within 6 pt): the left column comes first
        _, _, bbox, chosen = min((c for c in cands if c[0] <= top + 6), key=lambda c: c[1])
    else:  # no block geometry (text input): first run of prose
        chosen, run = [], []
        for s in first:
            if s.kind == Kind.TEXT and len(s.text.split()) >= 6 and not _AUTHOR_LIST.search(s.text):
                run.append(s)
            elif run and sum(len(x.text.split()) for x in run) >= 80:
                break
            else:
                run = []
        chosen = run if sum(len(x.text.split()) for x in run) >= 80 else []
    if not chosen:
        return
    ids = {id(s) for s in chosen}
    for s in chosen:
        s.section = "abstract"
    for s in first:
        if id(s) not in ids and s.kind in (Kind.TEXT, Kind.CAPTION) and not _AUTHOR_LIST.search(s.text)                 and not _AFFILIATION.search(s.text) and len(s.text.split()) >= 6:
            s.section = "introduction"


_AFFILIATION = re.compile(r"(?:\b(?:Department|Institute|University|School|Center|Centre|Hospital|Laboratory|"
                          r"College|Program)\b.*){2}|\b[Ee]-?mail\b|contributed equally")


# "Mathys1,2,10, Jose Davila-Velderrain3,4,10," / "Fay Wong,1,3,4 Austin Mattox,1,2"
_AUTHOR_LIST = re.compile(r"(?:[A-Za-zÀ-ɏ]+\.?,?\d+(?:,\d+)*[,*]?\s+[A-Z][\wÀ-ɏ.-]*.*){3}")


# ----------------------------------------------------------------- text / markdown

def load_text(path: str | Path) -> Document:
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    sentences: list[Sentence] = []
    references_text: list[str] = []
    title = ""
    section = "front matter"
    para_no = 0
    in_refs = False
    n = 0
    for block in re.split(r"\n\s*\n", raw):
        block = block.strip()
        if not block:
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", block)
        first_line = block.splitlines()[0].strip()
        if m or (len(block.splitlines()) == 1 and looks_like_heading(first_line, 12, 10, True)):
            heading = m.group(2).strip() if m else first_line
            if not title and (m and len(m.group(1)) == 1):
                title = heading
            section = canonical_section(heading, section)
            in_refs = section == "references"
            para_no += 1
            n += 1
            sentences.append(Sentence(f"p{para_no}.s{n}", heading, para_no, section, Kind.HEADING))
            continue
        if in_refs:
            references_text += [ln.strip() for ln in block.splitlines() if ln.strip()]
            continue
        para_no += 1
        n = 0
        text = " ".join(ln.strip() for ln in block.splitlines())
        kind = Kind.CAPTION if _CAPTION_RE.match(text) else Kind.TEXT
        if text.startswith("|"):  # markdown table
            rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in block.splitlines()
                    if ln.strip().startswith("|") and not re.fullmatch(r"\|[\s:|-]+\|?", ln.strip())]
            header = rows[0] if rows else []
            for r in rows[1:]:
                n += 1
                cells = [f"{h}: {c}" for h, c in zip(header, r) if c]
                sentences.append(Sentence(f"p{para_no}.s{n}", "Table row — " + " | ".join(cells),
                                          para_no, section, Kind.TABLE))
            continue
        parts = [text] if kind == Kind.CAPTION else split_sentences(text)
        for s in parts:
            n += 1
            sentences.append(Sentence(f"p{para_no}.s{n}", s, para_no, section, kind))
    references = parse_references(references_text)
    link_citations(sentences, references)
    return Document(title=title or Path(path).stem, source=str(path), sentences=sentences, references=references)


# ----------------------------------------------------------------- bibliography

def parse_references(chunks: list) -> list[Reference]:
    """Split the bibliography into entries.

    `chunks` are text blocks, optionally as (bbox, text). Numbered styles ([12], 12.) are split on the
    numbers; author-year styles are grouped by layout: a block continues the current entry when it is
    indented (hanging indent) or when the entry does not look finished yet.
    """
    items = [c if isinstance(c, tuple) else (None, c) for c in chunks]
    text = "\n".join(t for _, t in items)
    refs: list[Reference] = []
    for pattern in (r"(?:^|\s)\[(\d{1,3})\]\s+", r"(?:^|\n)\s*(\d{1,3})\.\s+(?=[A-ZÀ-Þ])"):
        numbered = re.split(pattern, text)
        labels = [int(numbered[i]) for i in range(1, len(numbered) - 1, 2)]
        sequential = len(labels) >= 3 and labels[0] <= 2 and \
            sum(b == a + 1 for a, b in zip(labels, labels[1:])) >= 0.7 * (len(labels) - 1)
        if sequential:
            for i in range(1, len(numbered) - 1, 2):
                refs.append(Reference(id=f"ref{numbered[i]}", label=numbered[i],
                                      text=re.sub(r"\s+", " ", numbered[i + 1]).strip()))
            return refs
    finished = re.compile(r"(?:\.|\d{4}[a-z]?\)?\.?|doi\S*|https?://\S+|\d+[-–]\d+\.?)$", re.I)
    entries: list[str] = []
    entry_x0 = None
    prev = None
    for box, t in items:
        t = re.sub(r"\s+", " ", t).strip()
        if not t:
            continue
        cont = False
        if entries and box is not None and prev is not None:
            gap = box[1] - prev[3]
            line_h = min(14.0, max(6.0, prev[3] - prev[1]))
            near = -2 <= gap < 0.7 * line_h
            indented = entry_x0 is not None and box[0] > entry_x0 + 3
            cont = near and (indented or not finished.search(entries[-1]))
        elif entries and box is None:
            cont = not finished.search(entries[-1])
        if cont:
            entries[-1] = (entries[-1][:-1] + t) if entries[-1].endswith("-") else entries[-1] + " " + t
        else:
            entries.append(t)
            entry_x0 = box[0] if box is not None else None
        prev = box
    for i, c in enumerate(e for e in entries if len(e) >= 25):
        key = first_author_key(c)
        refs.append(Reference(id=f"ref{i + 1}", label=f"{key[0].title()} {key[1]}" if key else str(i + 1),
                              text=c))
    return refs


def link_citations(sentences: list[Sentence], refs: list[Reference]) -> None:
    by_num = {r.label: r.id for r in refs if r.label.isdigit()}
    by_author: dict[tuple[str, str], str] = {}
    for r in refs:
        key = first_author_key(r.text)
        if key:
            by_author.setdefault(key, r.id)
    for s in sentences:
        if s.kind in (Kind.HEADING, Kind.REFERENCE):
            continue
        nums = numeric_citations(s.text)
        ids = [by_num[n] for n in nums if n in by_num]
        for cit in author_year_citations(s.text):
            name, year = cit.rsplit(" ", 1)
            surname = name.split()[-1].lower()
            if (surname, year) in by_author:
                ids.append(by_author[(surname, year)])
        if not ids and (nums or _AUTHOR_YEAR.search(s.text)):
            ids = ["unresolved"]
        s.citations = list(dict.fromkeys(ids))


def load(path: str | Path) -> Document:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        return load_pdf(p)
    return load_text(p)


_PUBLISHER = re.compile(r"ARTICLE TOOLS|CONTENT RELATED|PERMISSIONS\s+http|Use of this article is subject to the Terms|"
                        r"REFERENCES\s+This article cites|Downloaded from http|Terms of Service|"
                        r"is a registered trademark of AAAS|Rights and permissions", re.I)


def _drop_publisher_pages(sentences: list[Sentence]) -> None:
    """Reprint cover sheets and 'related content' pages (Science, Nature, NEJM downloads) mix blurbs about other
    articles with this one; nothing on them is evidence. A page with two or more such markers is set aside."""
    by_page: dict[int, list[Sentence]] = {}
    for s in sentences:
        by_page.setdefault(s.page, []).append(s)
    last = max(by_page, default=0)
    for pg, ss in by_page.items():
        hits = sum(1 for s in ss if _PUBLISHER.search(s.text))
        if hits >= 2 and pg >= max(2, last - 2):
            for s in ss:
                if s.kind != Kind.REFERENCE:
                    s.kind = Kind.FRAGMENT
                    s.section = "publisher page"
