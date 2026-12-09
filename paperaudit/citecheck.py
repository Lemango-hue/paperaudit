"""Re-check every citation of a dossier against the source files, independently of the pipeline that wrote it.

  * a quote from the paper   -> the PDF page is opened again and the quote must be there, word for word (after
                                Unicode/spacing normalisation); if it sits on the next or previous page, the page
                                number is corrected
  * a table row of the paper -> every cell value of the row must be on that page
  * a data cell              -> the file is read again; the named row and column must exist and hold the number
  * a column sum / row count -> recomputed from the file
  * a file / file and line   -> the file (and line) must exist

Nothing is deleted: the result is a count ("N of M citations confirmed"), the list of the ones that could not be
confirmed, and page corrections. A "Supported" verdict whose every quote fails is lowered to "Partially supported".
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_SENT = re.compile(r"\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\]·]+?) · p\. (?P<page>\d+) · [^\[\]]*?sentence (?P<sid>p\d+\.s\d+)\]")
_DATA_CELL = re.compile(r"\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\],]+?)(?: \[(?P<sheet>[^\]]+)\])?, row (?P<row>\d+)"
                        r"(?: \([^)]*\))?, column '(?P<col>[^']+)'")
_DATA_SUM = re.compile(r"\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\],:]+?)(?: \[(?P<sheet>[^\]]+)\])?, column '(?P<col>[^']+)': "
                       r"(?P<how>sum|mean|median) of (?P<n>\d+) values")
_DATA_COUNT = re.compile(r"\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\]:]+?)(?: \[(?P<sheet>[^\]]+)\])?: (?P<k>\d+)(?:/\d+)? rows with "
                         r"(?P<col>.+?) = '(?P<val>[^']*)'")
_FILE = re.compile(r"^\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\]·,:]+?)(?: · p\. 1)?\]$")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl")
    return re.sub(r"[^a-z0-9]+", "", s)


@lru_cache(maxsize=64)
def _pages(path: str) -> tuple[str, ...]:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        import pymupdf

        with pymupdf.open(str(p)) as d:
            return tuple(norm(pg.get_text("text")) for pg in d)
    return (norm(p.read_text(encoding="utf-8", errors="replace")),)


@lru_cache(maxsize=64)
def _tables(path: str):
    from .data import read_table_file

    p = Path(path)
    tables, _ = read_table_file(p, p.name)
    return tables


def _follows(pages: tuple[str, ...], pa: int, a: str, b: str) -> bool:
    """b continues a where a break puts it: soon after a on its page (past a figure caption), or at the top of
    the next page (past its running header) when a closes its page."""
    here = pages[pa - 1]
    end = here.rfind(a) + len(a)
    j = here.find(b, end)
    if 0 <= j - end <= 1500:
        return True
    return pa < len(pages) and len(here) - end <= 1500 and 0 <= pages[pa].find(b) <= 400


def _quote_on_page(folder: Path, file: str, page: int, quote: str, table: bool = False) -> int | None:
    """The page (1-based) where the quote is, looking at the cited page first, then its neighbours. table: the
    quote is (part of) a table row as the reader renders it ("header: cell | header: cell")."""
    pages = _pages(str(folder / file))
    q = quote
    if q.startswith("Table row — ") or " row — " in q[:40] or table:
        # a header's footnote mark (^, &, *, †) may be printed apart from it: marks are not words to find
        # the values of each cell (a merged header line is the reader's, not the page's words in that order)
        cells = [re.sub(r"[\^&*†‡§]+", " ", c.split(": ", 1)[-1]) for c in q.split(" — ", 1)[-1].split(" | ")]
        # cell by cell, word by word: a PDF table cell can hold two values ("281 147") laid out apart on the page
        tokens = [norm(w) for c in cells for w in c.split() if norm(w)]
        for pg in (page, page - 1, page + 1):
            if 1 <= pg <= len(pages) and tokens and all(t in pages[pg - 1] for t in tokens):
                return pg
        return None
    nq = norm(q)
    if len(nq) > 400:  # long passages: their beginning and end must both be there
        parts = [nq[:150], nq[-150:]]
    else:
        parts = [nq]
    for pg in (page, page - 1, page + 1):
        if 1 <= pg <= len(pages) and all(x in pages[pg - 1] for x in parts):
            return pg
    # a sentence that the reader glued back across a column or page break: each half on the cited page or next
    if len(nq) >= 80:
        cut = len(nq) // 2
        for k in range(cut - 30, cut + 30, 3):
            a, b = nq[:k], nq[k:]
            pa = next((pg for pg in (page, page - 1) if 1 <= pg <= len(pages) and a in pages[pg - 1]), None)
            if pa and _follows(pages, pa, a, b):
                return pa
        # two halves found apart on the same page (text interleaved with a figure label)
        a, b = nq[: len(nq) // 2], nq[len(nq) // 2:]
        if 1 <= page <= len(pages) and a[:60] in pages[page - 1] and b[-60:] in pages[page - 1]:
            here = pages[page - 1]
            i, j = here.find(a[:60]), here.find(b[-60:])
            if 0 <= j - i <= len(nq) + 1500:  # in that order, and close: not two passages from far apart
                return page
    # the break anywhere in the sentence (a few words at the foot of a page, the rest on the next one, or the
    # rest after a figure caption): the longest beginning found on the page, then the rest whole on it or the next
    if len(nq) >= 40:
        for pa in (page, page - 1):
            if not 1 <= pa <= len(pages):
                continue
            lo, hi = 0, len(nq)
            while lo < hi:  # a prefix found means every shorter one is found too
                mid = (lo + hi + 1) // 2
                if nq[:mid] in pages[pa - 1]:
                    lo = mid
                else:
                    hi = mid - 1
            rest = nq[lo:]
            here = pages[pa - 1]
            end = here.rfind(nq[:lo]) + lo
            # a long beginning may end in a short rest ("… the normative" + "model"); a short beginning (two words
            # at the foot of the page) needs a long rest and must be the very end of the page text
            if not rest or lo < 10 or (lo < 60 and len(rest) < 8) or (lo < 20 and (len(rest) < 30 or len(here) - end > 300)):
                continue
            # the rest must come where a break puts it, so two unrelated passages cannot be stitched together:
            # on the same page soon after the beginning (past a figure caption), or at the top of the next page
            # (past its running header)
            j = here.find(rest, end)
            if 0 <= j - end <= 1500:
                return pa
            if pa < len(pages) and len(here) - end <= 1500 and 0 <= pages[pa].find(rest) <= 400:
                return pa  # the beginning closes its page (before the footer) and the rest opens the next
    # several sentences, the column broken by a figure's labels between them: the start and the end of each
    # sentence are on the cited page (or the next)
    sents = [norm(x) for x in re.split(r"(?<=[.;])\s+", q) if len(norm(x)) >= 40]
    if len(sents) >= 2 and 1 <= page <= len(pages):
        near = pages[page - 1] + (pages[page] if page < len(pages) else "")
        def found(x: str) -> bool:  # whole, or in two pieces split by a figure's labels
            return x in near or any(x[:k] in near and x[k:] in near for k in range(12, len(x) - 11))

        if all(found(x) for x in sents):
            return page
    # a figure's panel letter that the reader glued to the next line of text ("B" + "without the genotype score"):
    # the sentence without it is the page's text
    if len(q) > 40 and re.match(r"[A-Z][a-z]", q) and not table:
        return _quote_on_page(folder, file, page, q[1:])
    return None


def _number(s: str) -> float | None:
    try:
        return float(str(s).replace(",", "").rstrip("%"))
    except ValueError:
        return None


def _table(folder: Path, file: str, sheet: str | None):
    for t in _tables(str(folder / file)):
        if (t.sheet or None) == (sheet or None) or (sheet is None and len(_tables(str(folder / file))) == 1):
            return t
    return None


def _check_data(folder: Path, cite: str, number: str | None, how: str) -> bool | None:
    """True/False when the citation is a data location we can re-read, None when it is not one."""
    m = _DATA_CELL.search(cite)
    if m:
        t = _table(folder, m["file"], m["sheet"])
        if t is None or m["col"] not in t.header:
            return False
        rown = int(m["row"])
        if rown not in t.row_numbers:
            return False
        cell = t.rows[t.row_numbers.index(rown)][t.header.index(m["col"])]
        if how.startswith("conflict"):
            held = how.split("hold ")[-1]
            return str(cell) == held or _number(cell) == _number(held)
        if number is None or how in ("fraction",):
            return True
        v, c = _number(number), _number(cell)
        if v is None:
            return True
        if c is None:  # "37/105" style cell
            fm = re.fullmatch(r"(\d+)\s*/\s*(\d+)", str(cell).strip())
            if fm:
                a, b = int(fm[1]), int(fm[2])
                return v in (a, b) or abs(100 * a / b - v) < 1
            return False
        dec = len(number.rstrip("%").split(".")[1]) if "." in number else 0
        tol = 0.5 * 10 ** -dec + 1e-9
        return abs(c - v) <= tol or abs(100 * c - v) <= tol or abs(c / 100 - v) <= tol
    m = _DATA_SUM.search(cite)
    if m:
        t = _table(folder, m["file"], m["sheet"])
        if t is None or m["col"] not in t.header:
            return False
        vals = [_number(r[t.header.index(m["col"])]) for r in t.rows]
        vals = [x for x in vals if x is not None]
        if m["how"] == "sum":
            got = sum(vals)
        elif m["how"] == "mean":
            got = sum(vals) / max(1, len(vals))
        else:
            s = sorted(vals)
            got = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
        v = _number(number) if number else None
        return len(vals) == int(m["n"]) and (v is None or abs(got - v) <= 0.5 + 1e-9 or abs(got - v) / max(abs(v), 1e-9) < 0.01)
    m = _DATA_COUNT.search(cite)
    if m:
        t = _table(folder, m["file"], m["sheet"])
        if t is None or m["col"] not in t.header:
            return False
        j = t.header.index(m["col"])
        return sum(1 for r in t.rows if str(r[j]).strip() == m["val"]) == int(m["k"])
    return None


CODE_LINE = re.compile(r"\[(?P<pid>[^\[\]·]+?) · (?P<file>[^\[\]·]+?) · line (?P<line>\d+)\]")


def code_lines(folder: Path, file: str) -> list[str] | None:
    """The lines of a code file as codecheck numbered them (a notebook: its code cells, in order)."""
    p = Path(folder) / file
    try:
        if p.suffix.lower() == ".ipynb":
            import json

            nb = json.loads(p.read_text(encoding="utf-8", errors="replace"))
            return [ln for c in nb.get("cells", []) if c.get("cell_type") == "code"
                    for ln in ("".join(c.get("source", "")) if isinstance(c.get("source"), list)
                               else str(c.get("source", ""))).splitlines()]
        return p.read_text(encoding="utf-8", errors="replace").splitlines()
    except (OSError, ValueError):
        return None


def _code_line_ok(folder: Path, file: str, line: int, quote: str) -> bool:
    lines = code_lines(folder, file)
    return bool(lines) and 1 <= line <= len(lines) and bool(norm(quote)) and norm(quote) in norm(lines[line - 1])


def check_dossier(d: dict, folder: str | Path) -> dict:
    """Re-check the citations of a dossier (in place: page corrections, one verdict downgrade rule).
    Returns {"checked", "confirmed", "page_corrected", "unresolved": [...]}."""
    folder = Path(folder)
    res = {"checked": 0, "confirmed": 0, "page_corrected": 0, "unresolved": []}

    def tick(ok: bool, cite: str, what: str) -> None:
        res["checked"] += 1
        if ok:
            res["confirmed"] += 1
        else:
            res["unresolved"].append({"cite": cite, "what": what[:160]})

    for c in d.get("claims", []):
        for k, cite in enumerate(c.get("stated_at", [])):
            m = _SENT.search(cite)
            if m:
                tick((folder / m["file"]).exists() and int(m["page"]) <= len(_pages(str(folder / m["file"]))),
                     cite, f"claim {c['n']} location")
        quotes_ok = []
        for e in c.get("evidence", []):
            m = _SENT.search(e["cite"])
            if not m or not (folder / m["file"]).exists():
                continue
            pg = _quote_on_page(folder, m["file"], int(m["page"]), e["quote"],
                                table=bool(re.search(r"·\s*Table\s+\w+\s*·", e["cite"])))
            if pg is not None and pg != int(m["page"]):
                e["cite"] = e["cite"].replace(f"· p. {m['page']} ·", f"· p. {pg} ·")
                res["page_corrected"] += 1
            tick(pg is not None, e["cite"], f"claim {c['n']} quote: {e['quote']}")
            quotes_ok.append(pg is not None)
        for x in c.get("data", []):
            ok = _check_data(folder, x["cite"], x.get("number"), str(x.get("how", "")))
            if ok is not None:
                tick(ok, x["cite"], f"claim {c['n']} data {x.get('number')}")
        if c.get("verdict") == "Supported" and quotes_ok and not any(quotes_ok) and not c.get("data"):
            c["verdict"] = "Partially supported"
            c["rationale"] = (c.get("rationale", "") + " (Lowered: none of its quotes could be found again in the PDF.)").strip()
    ex = d.get("expert") or {}  # the expert assessment: each point's quote, like any other quote of the paper
    for p in [ex.get("conclusion") or {}] + ex.get("major", []) + ex.get("minor", []) + ex.get("strengths", []):
        m = _SENT.search(p.get("cite", ""))
        if not m or not p.get("quote") or not (folder / m["file"]).exists():
            continue
        pg = _quote_on_page(folder, m["file"], int(m["page"]), p["quote"],
                            table=bool(re.search(r"·\s*Table\s+\w+\s*·", p["cite"])))
        tick(pg is not None, p["cite"], f"expert assessment quote: {p['quote']}")
    cm = d.get("code_vs_methods") or {}  # the code against the methods: the paper sentence and the code line
    for p in (cm.get("differ") or []) + (cm.get("agree") or []):
        m = _SENT.search(p.get("paper_cite", ""))
        if m and (folder / m["file"]).exists():
            pg = _quote_on_page(folder, m["file"], int(m["page"]), p.get("paper_quote", ""))
            tick(pg is not None, p["paper_cite"], f"code check, paper quote: {p.get('paper_quote', '')}")
        mc = CODE_LINE.search(p.get("code_cite", ""))
        if mc:
            tick(_code_line_ok(folder, mc["file"], int(mc["line"]), p.get("code_quote", "")), p["code_cite"],
                 f"code check, code line: {p.get('code_quote', '')}")
    dc = d.get("data_and_code_check", {})
    for v in dc.get("verified", []) + dc.get("failed", []):
        ok = _check_data(folder, v["cite"], None, "")
        if ok is not None:
            tick(ok, v["cite"], v.get("what", ""))
    for sec in ("documented_problems", "missing_information"):
        for p in d.get("reporting_gaps", {}).get(sec, []):
            cite = p.get("cite", "")
            m = _FILE.match(cite)
            if m and m["file"].strip() != d.get("paper_id"):
                f = m["file"].split(",")[0].strip()
                if f.startswith(("sources.csv", "README.md")) or "line" in f:
                    continue
                tick((folder / f).exists(), cite, p.get("text", ""))
    return res
