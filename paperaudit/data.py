"""Read a paper's data files and turn them into checkable facts.

Every fact carries its exact location ("data/table_2.csv, row 3 (TP53), column point_mutation_pct"),
so a number in the dossier can always be traced to the cell, the column total or the row count
it came from. No pandas: csv, openpyxl and xlrd only (pure Python, runs anywhere).

Three things come out of a data folder:
  * tables  - header + rows, with the spreadsheet row number of each row
  * facts   - numbers the data states or implies: cells, row counts, category counts, column sums and
              means, fractions written as "37/105", and percentages recomputed from them
  * checks  - internal consistency tests that need no model: a "37/105" next to a "35" percent,
              frequencies that should add up to 1, a confidence interval that does not contain its
              estimate. A failed check is a documented problem; a passed one is a reproduced number.
"""

from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

DATA_EXT = {".csv", ".tsv", ".txt", ".xlsx", ".xlsm", ".xls"}
CODE_EXT = {".py", ".r", ".ipynb", ".m", ".jl", ".sh", ".do", ".sas", ".stan", ".rmd", ".qmd"}
BIG_TABLE = 400        # above this many rows, cells are not indexed one by one (too many chance matches)
MAX_ROWS = 60000       # rows read per sheet


@dataclass
class Table:
    file: str            # path relative to the paper folder, e.g. "data/table_2.csv"
    sheet: str           # "" for csv
    header: list[str]
    rows: list[list]     # cell values: float, or str when not numeric
    row_numbers: list[int]  # spreadsheet / file line number of each row (1-based, header counted)
    header_row: int = 1

    @property
    def id(self) -> str:
        return f"{self.file}" + (f" [{self.sheet}]" if self.sheet else "")

    def where(self, i: int | None = None, col: int | None = None) -> str:
        s = self.id
        if i is not None:
            label = self.row_label(i)
            s += f", row {self.row_numbers[i]}" + (f" ({label})" if label else "")
        if col is not None and col < len(self.header):
            s += f", column {self.header[col]!r}"
        return s

    def row_label(self, i: int) -> str:
        for v in self.rows[i][:2]:
            if isinstance(v, str) and v.strip() and not _FRACTION.fullmatch(v.strip()):
                return v.strip()[:60]
        return ""

    def column(self, j: int) -> list:
        return [r[j] if j < len(r) else None for r in self.rows]


@dataclass
class Fact:
    value: float
    where: str           # exact location
    how: str             # "cell" | "rows" | "count" | "sum" | "mean" | "fraction" | "percent"
    words: set[str] = field(default_factory=set)  # row label + column name tokens, to match claims
    shown: str = ""      # the value as written in the file
    rw: set[str] = field(default_factory=set)     # row label / category words
    cw: set[str] = field(default_factory=set)     # column / sheet / file words
    row: str = ""        # "<table id>#<row index>" for cells: numbers of one row belong together


@dataclass
class Check:
    ok: bool
    what: str            # plain statement of what was recomputed
    where: str
    detail: str = ""


@dataclass
class DataBundle:
    folder: str
    tables: list[Table] = field(default_factory=list)
    facts: list[Fact] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    unread: list[tuple[str, str]] = field(default_factory=list)   # (file, reason)
    code_files: list[str] = field(default_factory=list)
    docs: list[str] = field(default_factory=list)                 # README / .Rd / text documentation


# ----------------------------------------------------------------- reading

_NUM = re.compile(r"^[<>≤≥~]?\s*[-−+]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?\s*%?$")
_FRACTION = re.compile(r"(\d+)\s*/\s*(\d+)")


def to_number(v) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return None if (isinstance(v, float) and math.isnan(v)) else float(v)
    s = str(v).strip().replace("−", "-")
    if not s or not _NUM.match(s) or s[0] in "<>≤≥~":
        return None
    s = s.rstrip("%").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


class Num(float):
    """A number that remembers how the file wrote it ("0.900" keeps its three decimals)."""
    raw = ""

    def __new__(cls, value: float, raw: str):
        o = super().__new__(cls, value)
        o.raw = raw
        return o

    def __str__(self) -> str:
        return self.raw


def _clean(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int) or (isinstance(v, float) and v.is_integer() and abs(v) < 1e15):
        return Num(float(v), str(int(v)))
    if isinstance(v, float):
        return Num(v, repr(v))
    s = str(v).strip()
    n = to_number(s)
    return Num(n, s.replace(",", "")) if n is not None and not s.endswith("%") else s


def _header_index(raw: list[list]) -> int:
    """The header is the first of the top rows that is mostly text and as wide as the data under it
    (supplementary tables often open with a title line)."""
    width = max((sum(1 for c in r if c not in ("", None)) for r in raw[:30]), default=0)
    for i, r in enumerate(raw[:15]):
        cells = [c for c in r if c not in ("", None)]
        texts = [c for c in cells if isinstance(c, str) and to_number(c) is None]
        if cells and len(cells) >= max(2, 0.6 * width) and len(texts) >= 0.6 * len(cells):
            return i
    return 0


def _make_table(file: str, sheet: str, raw: list[list], first_line: int = 1) -> Table | None:
    raw = [[_clean(c) for c in r] for r in raw]
    raw = [r for r in raw if any(c != "" for c in r)] if len(raw) < 50 else raw
    if len(raw) < 2:
        return None
    h = _header_index(raw)
    width = max(len(r) for r in raw)
    header = [str(c) if c != "" else f"col{j + 1}" for j, c in enumerate(raw[h] + [""] * (width - len(raw[h])))]
    rows, nums = [], []
    for k, r in enumerate(raw[h + 1:], start=h + 2):
        if not any(c != "" for c in r):
            continue
        rows.append(r + [""] * (width - len(r)))
        nums.append(first_line - 1 + k)
    if not rows:
        return None
    return Table(file=file, sheet=sheet, header=header, rows=rows, row_numbers=nums, header_row=first_line + h)


# ----------------------------------------------------------------- printed results of the authors' code

OUTPUT_EXT = {".ipynb", ".log", ".out", ".rout", ".lst"}   # a notebook's stored outputs, an R / Stata / SAS log
PRINTED = "__printed__"   # marks facts read from printed output: matched more strictly, never used to contradict
_OUT_NUM = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?%?(?![\w.]*[A-Za-z_])")
MAX_OUT_LINES = 400
_PRINTED_TXT = re.compile(r"^(?:Call:|Coefficients:|Residuals?:|> \w|\. (?:reg|logit|tab|summ)|\s*Estimate\s+Std)", re.M)


def _printed_table(file: str, sheet: str, lines: list[tuple[int, str]]) -> Table | None:
    """One row per printed line that holds a number: the line's words (numbers, brackets and quotes taken out)
    as its label, then each number as printed ("value 1", "value 2", ...)."""
    raw, nums = [], []
    for ln, line in lines:
        if len(raw) >= MAX_OUT_LINES:
            break
        found = [m.group(0) for m in _OUT_NUM.finditer(line)]
        if not found or len(line) > 300:
            continue
        label = re.sub(r"\s+", " ", re.sub(r"[()\[\]{}'\"`|]", " ", _OUT_NUM.sub(" ", line))).strip(" :=,;-")[:60]
        if not re.search(r"[A-Za-z]{3}", label) or line.lstrip().startswith("<"):
            continue  # a bare row of numbers, or an object's repr ("<Figure size 720x216 with 2 Axes>")
        raw.append([label] + found)
        nums.append(ln)
    if not raw:
        return None
    width = 1 + max(len(r) - 1 for r in raw)
    header = ["printed line"] + [f"value {k}" for k in range(1, width)]
    rows = [[r[0]] + [_clean(x) if not x.endswith("%") else x for x in r[1:]] + [""] * (width - len(r)) for r in raw]
    return Table(file=file, sheet=sheet, header=header, rows=rows, row_numbers=nums, header_row=0)


def read_output_file(path: Path, rel: str) -> list[Table]:
    """The results a notebook or a log shows as the authors ran it (nothing is executed)."""
    ext = path.suffix.lower()
    try:
        if ext == ".ipynb":
            import json

            nb = json.loads(path.read_text(encoding="utf-8", errors="replace"))
            out = []
            for i, cell in enumerate(nb.get("cells", []), 1):
                text = []
                for o in cell.get("outputs", []) or []:
                    t = o.get("text") or (o.get("data") or {}).get("text/plain") or ""
                    text.append("".join(t) if isinstance(t, list) else str(t))
                lines = [(k, ln) for k, ln in enumerate("\n".join(text).splitlines(), 1)]
                t = _printed_table(rel, f"cell {i} output", lines)
                if t:
                    out.append(t)
            return out
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        t = _printed_table(rel, "printed output", list(enumerate(text.splitlines(), 1)))
        return [t] if t else []
    except Exception:  # unreadable: nothing is taken from it
        return []


def read_table_file(path: Path, rel: str) -> tuple[list[Table], str]:
    ext = path.suffix.lower()
    if ext in OUTPUT_EXT:
        return read_output_file(path, rel), ""
    try:
        if ext in (".csv", ".tsv", ".txt"):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            if ext == ".txt" and text.count("\t") < 3 and text.count(",") < 3:
                if _PRINTED_TXT.search(text):  # a saved console session (R "Call:" / "Coefficients:", Stata ". regress")
                    t = _printed_table(rel, "printed output", list(enumerate(text.splitlines(), 1)))
                    if t:
                        return [t], ""
                return [], "plain text (kept as documentation)"
            dialect = "excel-tab" if ext == ".tsv" or text.count("\t") > text.count(",") else "excel"
            raw = list(csv.reader(text.splitlines()[:MAX_ROWS], dialect=dialect))
            t = _make_table(rel, "", raw)
            return ([t] if t else []), ""
        if ext in (".xlsx", ".xlsm"):
            import openpyxl

            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            out = []
            for ws in wb.worksheets:
                raw = []
                for r in ws.iter_rows(values_only=True):
                    raw.append(list(r))
                    if len(raw) >= MAX_ROWS:
                        break
                t = _make_table(rel, ws.title, raw)
                if t:
                    out.append(t)
            wb.close()
            return out, ""
        if ext == ".xls":
            import xlrd

            wb = xlrd.open_workbook(str(path))
            out = []
            for sh in wb.sheets():
                raw = [sh.row_values(i) for i in range(min(sh.nrows, MAX_ROWS))]
                t = _make_table(rel, sh.name, raw)
                if t:
                    out.append(t)
            return out, ""
    except Exception as e:  # unreadable file: say so, never guess its content
        return [], f"could not be read ({type(e).__name__}: {str(e)[:80]})"
    return [], "unsupported format"


def load_data(folder: str | Path, skip: set[str] | None = None) -> DataBundle:
    """Every data / code / documentation file under a paper folder (except the paper itself)."""
    folder = Path(folder)
    b = DataBundle(folder=str(folder))
    skip = skip or set()
    for p in sorted(folder.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(folder).as_posix()
        ext = p.suffix.lower()
        if rel in skip or ext == ".pdf":
            continue
        if ext in CODE_EXT:
            b.code_files.append(rel)
            if ext == ".ipynb":  # its stored outputs are results the authors printed
                b.tables.extend(read_output_file(p, rel))
        elif ext in OUTPUT_EXT:
            b.tables.extend(read_output_file(p, rel))
        elif ext in (".md", ".rd", ".rst") or p.name.upper() in ("DESCRIPTION", "LICENSE", "README"):
            b.docs.append(rel)
        elif ext in DATA_EXT:
            tables, why = read_table_file(p, rel)
            b.tables.extend(tables)
            if why and not tables:
                (b.docs if why.startswith("plain text") else b.unread).append(rel if why.startswith("plain") else (rel, why))
        elif ext in (".rda", ".rdata", ".rds", ".h5", ".h5ad", ".mat", ".sav", ".dta", ".parquet", ".feather",
                     ".pkl", ".npy", ".npz", ".loom", ".mtx", ".gz", ".zip"):
            b.unread.append((rel, f"binary {ext} object; needs its native tool (not opened)"))
    for t in b.tables:
        if t.header[:1] == ["printed line"]:
            b.facts.extend(printed_facts(t))
            continue
        b.facts.extend(table_facts(t))
        b.checks.extend(table_checks(t))
    return b


# ----------------------------------------------------------------- facts

def _tok(s: str) -> set[str]:
    out = set()
    for w in re.findall(r"[a-z0-9]+", str(s).lower().replace("_", " ").replace(".", " ")):
        if len(w) > 1:
            out.add(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w)
    return out


def printed_facts(t: Table) -> list[Fact]:
    """Each number of a printed line, located to the line. No row key: printed output never anchors a
    contradiction or a swap, it can only show that the code printed the number a claim gives."""
    out = []
    where_words = _tok(t.sheet) | _tok(Path(t.file).stem) | {PRINTED}
    for i, r in enumerate(t.rows):
        lw = _tok(r[0])
        for j in range(1, len(t.header)):
            x = to_number(r[j])
            if x is not None:
                out.append(Fact(x, t.where(i, j), "cell", where_words | lw, str(r[j]), lw, where_words, ""))
    return out


def table_facts(t: Table) -> list[Fact]:
    out: list[Fact] = []
    n = len(t.rows)
    sheet_words = _tok(t.sheet) | _tok(Path(t.file).stem)
    out.append(Fact(n, f"{t.id}: {n} data rows", "rows", sheet_words, str(n), set(), sheet_words))
    for j, name in enumerate(t.header):
        col = t.column(j)
        vals = [to_number(v) for v in col]
        nums = [v for v in vals if v is not None]
        cw = _tok(name)
        # categories: how many rows carry each value (e.g. 1005 cancer patients, 812 healthy controls)
        texts = [v for v in col if isinstance(v, str) and v]
        distinct = set(texts)
        if texts and 1 < len(distinct) <= 40 and len(distinct) < len(texts) and len(texts) >= 0.5 * n:
            for v in distinct:
                k = sum(1 for x in texts if x == v)
                w = sheet_words | cw | _tok(v)
                out.append(Fact(k, f"{t.id}: {k} rows with {name} = {v!r}", "count", w, str(k),
                                _tok(v), sheet_words | cw))
                out.append(Fact(round(100 * k / n, 4), f"{t.id}: {k}/{n} rows with {name} = {v!r}",
                                "percent", w, f"{100 * k / n:.1f}%", _tok(v), sheet_words | cw))
        if len(nums) >= 2 and len(nums) >= 0.6 * n and n <= 5000:
            s = sum(nums)
            out.append(Fact(s, f"{t.id}, column {name!r}: sum of {len(nums)} values", "sum", sheet_words | cw, f"{s:g}",
                            set(), sheet_words | cw))
            m = s / len(nums)
            out.append(Fact(m, f"{t.id}, column {name!r}: mean of {len(nums)} values", "mean", sheet_words | cw,
                            f"{m:.4g}", set(), sheet_words | cw))
            srt = sorted(nums)
            med = srt[len(srt) // 2] if len(srt) % 2 else (srt[len(srt) // 2 - 1] + srt[len(srt) // 2]) / 2
            out.append(Fact(med, f"{t.id}, column {name!r}: median of {len(nums)} values", "median", sheet_words | cw,
                            f"{med:g}", set(), sheet_words | cw))
        if n <= BIG_TABLE:
            for i, v in enumerate(col):
                lw = _tok(t.row_label(i))
                x = to_number(v)
                if x is not None:
                    out.append(Fact(x, t.where(i, j), "cell", sheet_words | cw | lw, str(t.rows[i][j]), lw, sheet_words | cw,
                                    f"{t.id}#{i}"))
                elif isinstance(v, str):
                    m = _FRACTION.fullmatch(v.strip())
                    if m and int(m.group(2)) > 0:
                        a, b = int(m.group(1)), int(m.group(2))
                        loc = t.where(i, j)
                        out.append(Fact(a, loc, "fraction", sheet_words | cw | lw, v, lw, sheet_words | cw))
                        out.append(Fact(b, loc, "fraction", sheet_words | cw | lw, v, lw, sheet_words | cw))
                        out.append(Fact(round(100 * a / b, 4), loc + f" ({v} = {100 * a / b:.1f}%)", "percent",
                                        sheet_words | cw | lw, v, lw, sheet_words | cw))
    return out


# ----------------------------------------------------------------- checks

def _decimals(shown) -> int:
    s = str(shown)
    if isinstance(shown, float) and shown.is_integer():
        return 0
    return len(s.split(".")[1].rstrip("%")) if "." in s else 0


def table_checks(t: Table) -> list[Check]:
    out: list[Check] = []
    if len(t.rows) > BIG_TABLE:
        return out
    names = [h.lower() for h in t.header]
    # 1) "37/105" next to its percentage column
    for i, r in enumerate(t.rows):
        for j, v in enumerate(r):
            m = _FRACTION.fullmatch(v.strip()) if isinstance(v, str) else None
            if not m or int(m.group(2)) == 0:
                continue
            a, b = int(m.group(1)), int(m.group(2))
            if a == 0:
                continue  # 0/22 next to 0%: nothing to check
            stem = re.sub(r"(count|n|number|num)$", "", names[j].replace("_", " ").strip()).strip()
            for k, h in enumerate(names):
                if k != j and ("pct" in h or "percent" in h or "%" in h) and stem.split()[0:1] and \
                        stem.split()[0] in h.replace("_", " "):
                    p = to_number(r[k])
                    if p is None:
                        continue
                    exp = 100 * a / b
                    ok = abs(exp - p) <= 0.5 * 10 ** -_decimals(r[k]) + 0.51
                    out.append(Check(ok, f"{v} = {exp:.1f}% vs {t.header[k]} = {r[k]}", t.where(i, k),
                                     "" if ok else f"recomputed {exp:.2f}%, file says {r[k]}"))
    # 2) estimate inside its confidence interval
    for j, h in enumerate(names):
        if "lower" not in h and "lcl" not in h:
            continue
        base = h.replace("ci95_lower", "").replace("lower", "").replace("lcl", "")
        up = next((k for k, x in enumerate(names) if ("upper" in x or "ucl" in x)
                   and x.replace("ci95_upper", "").replace("upper", "").replace("ucl", "") == base), None)
        est = next((k for k, x in enumerate(names) if k not in (j, up) and base.strip("_") and
                    base.strip("_") in x and "lower" not in x and "upper" not in x and "p_value" not in x), None)
        if up is None or est is None:
            continue
        for i, r in enumerate(t.rows):
            lo, hi, e = to_number(r[j]), to_number(r[up]), to_number(r[est])
            if None in (lo, hi, e):
                continue
            ok = lo <= e <= hi
            out.append(Check(ok, f"{t.header[est]} {r[est]} within [{r[j]}, {r[up]}]", t.where(i, est),
                             "" if ok else "estimate outside its own confidence interval"))
    # 3) frequency / proportion columns that should add up to 1 (or 100)
    for j, h in enumerate(names):
        if not re.search(r"freq|proportion|fraction|share", h) or not 3 <= len(t.rows) <= 12:
            continue  # only the levels of one variable (alleles, categories) are expected to add up
        vals = [to_number(v) for v in t.column(j)]
        if any(v is None for v in vals) or len(vals) < 2:
            continue
        s = sum(vals)
        target = 100.0 if s > 2 else 1.0
        tol = len(vals) * 0.5 * 10 ** -max(_decimals(v) for v in t.column(j)) + 1e-9
        ok = abs(s - target) <= max(tol, 0.02 * target)
        if ok or abs(s - target) <= 0.1 * target:  # far off: the column is not a set of shares at all
                out.append(Check(ok, f"{t.header[j]} adds up to {s:g} (expected {target:g})", t.where(None, j),
                                 "" if ok else f"sum is {s:g}, not {target:g}"))
    # 4) frequency x denominator should be a whole number of chromosomes / people
    for j, h in enumerate(names):
        if "freq" not in h:
            continue
        stem = h.replace("frequency", "").replace("freq", "")
        den = next((k for k, x in enumerate(names) if k != j and x.startswith(stem.rstrip("_")) and
                    re.search(r"chromosomes|_n$|total|count|people|subjects|alleles", x)), None)
        if den is None:
            continue
        for i, r in enumerate(t.rows):
            f, d = to_number(r[j]), to_number(r[den])
            if f is None or d is None or d <= 0:
                continue
            half = 0.5 * 10 ** -_decimals(r[j])
            lo, hi = math.ceil((f - half) * d - 1e-9), math.floor((f + half) * d + 1e-9)
            ok = lo <= hi
            out.append(Check(ok, f"{t.header[j]} {r[j]} of {r[den]:g} = {f * d:.1f} " +
                             (f"(a whole count between {lo} and {hi} is consistent)" if ok else "(no whole count fits)"),
                             t.where(i, j), "" if ok else "the frequency cannot come from a whole count"))
    return out


# ----------------------------------------------------------------- matching claims to data

_CLAIM_NUM = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?:\s?%)?")


def claim_numbers(text: str) -> list[tuple[float, int, bool, str]]:
    """(value, decimals, is_percent, as written) for each number in a claim, skipping years and refs."""
    out = []
    for m in _CLAIM_NUM.finditer(text):
        s = m.group(0).replace("−", "-").strip()
        pct = s.endswith("%")
        core = s.rstrip("%").strip().replace(",", "") if re.fullmatch(r"[-\d,]+(?:\.\d+)?%?", s.replace(" ", "")) else s
        try:
            v = float(core.rstrip("%").strip())
        except ValueError:
            continue
        if not pct and v.is_integer() and 1900 <= v <= 2100:
            continue  # a year
        dec = len(core.split(".")[1]) if "." in core else 0
        out.append((v, dec, pct, s))
    return out


def matches(claim_value: float, dec: int, pct: bool, fact: Fact) -> bool:
    """Does the claim's number equal the fact once rounded the way the claim is written?"""
    f = fact.value
    tol = 0.5 * 10 ** -dec + 1e-9
    if abs(f - claim_value) <= tol:
        return True
    if pct and fact.how != "percent" and 0 < f <= 1 and abs(100 * f - claim_value) <= tol:
        return True  # 0.52 in the file, "52%" in the paper
    if not pct and 0 < claim_value <= 1 and fact.how == "percent" and abs(f / 100 - claim_value) <= tol:
        return True
    return False


_GENERIC = {"data", "table", "tables", "supplementary", "supplement", "value", "values", "rows", "row", "column",
            "col", "csv", "xlsx", "sheet", "summary", "the", "of", "in", "and", "with", "for", "to", "was", "were",
            "is", "are", "by", "on", "at", "as", "an", "or", "from", "figure", "fig", "total", "number", "count",
            "pct", "percent", "reported", "study", "group", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9"}


_RATE_COL = re.compile(r"pct|percent|%|rate|sensitivity|specificity|frequency|proportion|fraction|share|ratio", re.I)
_NEGATIVE = {"false", "no", "n"}
_NEGATION = re.compile(r"\b(not|no|none|without|never|negative|absent|lack)\b", re.I)
_P_THRESHOLD = re.compile(r"[pP]\s*[<≤=]")


def find_support(text: str, bundle: DataBundle) -> list[tuple[str, Fact]]:
    """Data facts that reproduce a number written in `text`. A number alone is not enough: the fact's
    row label and column name (or two words of its column name) must appear in the sentence, otherwise
    a 70 in some unrelated column would pass for evidence."""
    words = _tok(text) - _GENERIC
    low = text.lower()
    found = []
    for v, dec, pct, shown in claim_numbers(text):
        if not pct and dec == 0 and abs(v) < 10:
            continue  # "two", "3 groups": too common to trace
        best = None
        for f in bundle.facts:
            if not matches(v, dec, pct, f):
                continue
            if PRINTED in f.cw:
                # a printed line: its own words must name the quantity (two of them, or one for a number
                # precise enough not to be chance: three or more significant digits); a share as a share
                if pct and not (f.shown.endswith("%") or 0 < f.value <= 1):
                    continue
                r = len(words & (f.rw - _GENERIC))
                sig = len(re.sub(r"^[-0.]+", "", shown.rstrip("%").replace(",", "").replace(".", "")))
                if r >= 2 or (r >= 1 and sig >= 3):
                    score = 2 * r + min(dec, 3)
                    if best is None or score > best[0]:
                        best = (score, f)
                continue
            if pct and f.how in ("count", "sum", "rows", "mean", "median") and not re.search(r"pct|percent|%", f.where):
                continue  # "70%" is not "70 rows"
            if pct and f.how == "fraction":
                continue  # "12%" is not the 12 of "12/105"
            if pct and f.how == "cell" and 0 < f.value <= 1 and abs(100 * f.value - v) > 0.5 * 10 ** -dec + 1e-9:
                continue  # "1%" is not a 0.900 C statistic: a share must match as a share
            if pct and f.how == "cell" and f.value > 1 and not _RATE_COL.search(f.where):
                continue  # "20%" is not a cell of a "Patients (n)" column
            if f.how in ("count", "percent") and "rows with" in f.where and f.rw & _NEGATIVE and not _NEGATION.search(text):
                continue  # "95%" of rows where a flag is False says nothing about a positive claim
            if _P_THRESHOLD.search(text) and v in (0.05, 0.01, 0.001, 0.005, 0.1) and not pct:
                if re.search(rf"[pP]\s*[<≤]\s*0?{re.escape(shown.lstrip('0'))}", text):
                    continue  # "P < 0.01" is a significance threshold, not a value from the data
            r = len(words & (f.rw - _GENERIC))
            c = len(words & (f.cw - _GENERIC))
            if f.how == "fraction":
                ok = r >= 1 and c >= 1  # "16 of 21 genes" is not NF1's 16/105 unless NF1 is named
            elif f.how == "cell" or (f.how == "percent" and "rows with" not in f.where):
                ok = (r >= 1 and c >= 1) or (c >= 2 and not (f.rw - _GENERIC)) or c >= 3
            elif f.how in ("count", "percent"):
                if f.how == "percent" and not pct:
                    continue
                yes_no = f.rw <= {"yes", "no", "true", "false", "y", "n"}
                ok = (c >= 1 and r >= 1) or (yes_no and c >= 2)
            elif f.how in ("mean", "median"):
                ok = c >= 2 and (f.how in low or (f.how == "mean" and "average" in low))
            else:  # sum, rows
                ok = c >= 2
            if not ok:
                continue
            score = 2 * r + c + (1 if f.how in ("cell", "fraction", "percent") else 0) + min(dec, 3)
            if best is None or score > best[0]:
                best = (score, f)
        if best:
            found.append((shown, best[1]))
    return _whole_breakdown(text, found, bundle)


_ROWS_WITH = re.compile(r"^(?P<table>.+?): \d+/\d+ rows with (?P<col>.+?) = (?P<level>'.*'|\".*\")$")


def _whole_breakdown(text: str, found: list[tuple[str, Fact]], bundle: DataBundle) -> list[tuple[str, Fact]]:
    """A claim that splits a whole into shares ("stage II 49%, stage I (20%), stage III (31%)") is backed by a
    category column only if every share it gives matches: one level that happens to agree while the levels the claim
    names next to it, computed the same way from the same column, do not is no evidence (the rows may not be the
    claim's patients). Such a column backs none of the claim's percentages; nothing is called a conflict."""
    pcts = [(v, dec) for v, dec, pct, _ in claim_numbers(text) if pct]
    if len(pcts) < 2:
        return found
    drop = set()
    for _, f in found:
        m = _ROWS_WITH.match(f.where) if f.how == "percent" else None
        if not m:
            continue
        key = (m["table"], m["col"])
        if key in drop:
            continue
        for g in bundle.facts:
            n = _ROWS_WITH.match(g.where) if g.how == "percent" else None
            if not n or (n["table"], n["col"]) != key or n["level"] == m["level"]:
                continue
            level = n["level"][1:-1].strip()
            if not level or not re.search(rf"(?<![\w-]){re.escape(level)}(?![\w-])", text):
                continue  # a level the claim does not name
            if not any(matches(v, dec, True, g) for v, dec in pcts):
                drop.add(key)
                break
    if not drop:
        return found
    return [(s, f) for s, f in found
            if not (f.how == "percent" and (m := _ROWS_WITH.match(f.where)) and (m["table"], m["col"]) in drop)]


def find_conflicts(text: str, bundle: DataBundle) -> list[tuple[str, Fact]]:
    """Numbers of the sentence that the data contradict. A number is contradicted when another number of
    the same sentence is found in a data table (the anchor) and, in that table, the cell the sentence points
    to (its row is anchored or named in the sentence, its column named by two words) holds a different value
    of the same precision (paper: "0.591 with the score", data: 0.581). Without an anchor nothing is
    claimed: an unmatched number may simply not be in the data."""
    words = _tok(text) - _GENERIC
    nums = [n for n in claim_numbers(text) if not (n[1] == 0 and not n[2] and abs(n[0]) < 10)]
    if len(nums) < 2:
        return []
    cells = [f for f in bundle.facts if f.how == "cell" and f.row]
    used: set[int] = set()          # facts that already match a number of the sentence
    rows: set[str] = set()
    per_row: dict[str, set[int]] = {}
    matched_nums: set[int] = set()
    for k, (v, dec, pct, _) in enumerate(nums):
        for f in cells:
            if matches(v, dec, pct, f) and (words & (f.cw - _GENERIC) or words & (f.rw - _GENERIC)):
                used.add(id(f))
                rows.add(f.row)
                per_row.setdefault(f.row, set()).add(k)
                matched_nums.add(k)
    if not rows:
        return []
    tables = {r.split("#")[0] for r in rows}
    out = []
    for k, (v, dec, pct, shown) in enumerate(nums):
        if k in matched_nums or v == 0 or dec == 0:
            continue  # whole numbers (counts, ages, sizes) are too often a different quantity altogether
        best = None
        for f in cells:
            if id(f) in used or f.row.split("#")[0] not in tables or _decimals(f.shown) != dec or f.value == 0:
                continue
            if matches(v, dec, pct, f):
                continue  # same value: not a conflict
            c = len(words & (f.cw - _GENERIC))
            r = len(words & (f.rw - _GENERIC))
            lone = (len(per_row.get(f.row, ())) >= 2 and r >= 1
                    and sum(1 for g in cells if g.row == f.row and id(g) not in used and _decimals(g.shown) == dec) == 1)
            if not lone and (c < 2 or not (f.row in rows or r >= 1)):
                continue  # (a lone unexplained cell of the anchored row needs no column words)
            rel = abs(f.value - v) / max(abs(f.value), abs(v))
            if rel > 0.6:
                continue
            extra = len((f.cw - _GENERIC) - words - {Path(f.where.split(",")[0]).stem})  # column words the sentence lacks
            score = c + 2 * r + (100 if f.row in rows else 0) - 0.5 * extra - rel  # the anchored row comes first
            if best is None or score > best[0]:
                best = (score, f)
        if best:
            out.append((shown, best[1]))
    return out


_GROUP_SYN = {"patient": "case", "case": "case", "affected": "case", "familial": "case", "proband": "case",
              "treated": "treated", "treatment": "treated", "intervention": "treated",
              "control": "control", "healthy": "control", "unrelated": "control", "normal": "control",
              "placebo": "placebo", "mutant": "mutant", "mutated": "mutant", "wild": "wild", "wildtype": "wild",
              "male": "male", "men": "male", "female": "female", "women": "female"}


def _groups(words) -> set[str]:
    return {_GROUP_SYN[w] for w in words if w in _GROUP_SYN}


def find_swaps(text: str, bundle: DataBundle) -> list[tuple[str, Fact, str, Fact]]:
    """Two figures attributed to the wrong groups: the sentence gives x to group A and y to group B, while the data
    hold y for A and x for B (same column, two group rows). Fires only when both figures sit exactly in the
    other group's cell and neither in its own."""
    toks = re.findall(r"[A-Za-z]+|\d+(?:\.\d+)?%?", text.replace("−", "-"))
    low = [t.lower().rstrip("s") if t.isalpha() and len(t) > 3 else t.lower() for t in toks]
    nums = [(i, t) for i, t in enumerate(toks) if re.fullmatch(r"\d+\.\d+%?", t)]
    if len(nums) < 2:
        return []
    cells = [f for f in bundle.facts if f.how == "cell" and f.row]
    out = []
    for a in range(len(nums)):
        for b in range(a + 1, len(nums)):
            (ia, xa), (ib, xb) = nums[a], nums[b]
            va, vb = float(xa.rstrip("%")), float(xb.rstrip("%"))
            da, db = len(xa.rstrip("%").split(".")[1]), len(xb.rstrip("%").split(".")[1])
            fa = [f for f in cells if matches(va, da, xa.endswith("%"), f)]
            fb = [f for f in cells if matches(vb, db, xb.endswith("%"), f)]
            for f1 in fa:
                for f2 in fb:
                    col1, col2 = f1.where.split(", column ")[-1], f2.where.split(", column ")[-1]
                    if f1.row == f2.row or col1 != col2 or f1.row.split("#")[0] != f2.row.split("#")[0]:
                        continue
                    g1, g2 = _groups(f1.rw), _groups(f2.rw)   # groups of the rows that hold xa and xb
                    if not g1 or not g2 or g1 & g2:
                        continue

                    na, nb = _group_of(text, xa), _group_of(text, xb)
                    if "respectively" in text.lower():
                        # "x and y ... in A and B, respectively": groups listed after the figures, else before them
                        after = text[max(text.find(xa), text.find(xb)):]
                        before = text[:min(text.find(xa), text.find(xb))]
                        for part, take in ((after, slice(0, 2)), (before, slice(-2, None))):
                            seq = list(dict.fromkeys(g for w in re.findall(r"[A-Za-z]+", part)
                                                     for g in _groups({_norm_word(w)}) if g in g1 | g2))
                            if len(seq) >= 2:
                                first, second = seq[take]
                                na, nb = ({first}, {second}) if text.find(xa) < text.find(xb) else ({second}, {first})
                                break
                    # the sentence puts xa next to group 2 and xb next to group 1: the data say the opposite
                    if na & g2 and nb & g1 and not (na & g1) and not (nb & g2):
                        out.append((xa, f2, xb, f1))
    return out


def _norm_word(w: str) -> str:
    w = w.lower()
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def _group_of(text: str, number: str) -> set[str]:
    """Groups named in the clause that holds the number; if that clause names none, those of the clause before."""
    clauses = re.split(r";|,|\bversus\b|\bvs\.?|\bcompared (?:with|to)\b|\bwhereas\b|\bwhile\b|\bbut\b", text)
    for i, c in enumerate(clauses):
        if re.search(rf"(?<![\d.]){re.escape(number)}(?![\d])", c):
            for back in range(i, -1, -1):
                g = _groups({_norm_word(w) for w in re.findall(r"[A-Za-z]+", clauses[back])})
                if g:
                    return g
            return set()
    return set()
