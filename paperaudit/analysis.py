"""Redo an analysis: recompute a claim's number from the paper's own data tables.

The model sees a catalogue of the tables (file, sheet, columns, a few rows) and writes a few lines of
plain Python that compute the quantity the claim reports. The code is checked before it runs (an AST
whitelist: no imports beyond math/statistics/collections/itertools/re, no file, network or system calls),
then executed in a separate process with a time limit, on a copy of the rows. The printed value is compared
with the claim's numbers, rounded the way the paper writes them.

Outcomes: reproduced (the value matches), differs (recomputed value disagrees: a question for the authors),
not computable (the tables do not hold what the claim needs: said so, never guessed).
"""

from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from .data import DataBundle, Table, claim_numbers
from .llm import LLM, warn

ALLOWED_IMPORTS = {"math", "statistics", "collections", "itertools", "re", "fractions"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "input",
                   "breakpoint", "getattr", "setattr", "delattr", "memoryview", "help", "exit", "quit"}

SYSTEM = """You reproduce numbers from a scientific paper using its own data tables.
You get a claim and a catalogue of tables. Each table is available in Python as TABLES["<table id>"], a dict with
"header" (list of column names) and "rows" (list of rows; each row is a list; numbers are floats, other cells strings).
Write short plain Python that computes the quantity the claim reports and stores it in a variable named RESULT
(a number). Only the modules math, statistics, collections, itertools, re may be imported. No files, no printing.
Cells can be empty strings: use the helper num(x), which returns a float or None, and skip None values.
Every number must come from TABLES (counts, filters, sums over rows): never type the claim's own numbers into the
code, that would reproduce nothing.
If the tables do not contain what is needed, do not invent anything: set "computable" to false.
Answer with JSON only:
{"computable": true|false, "reported": "<the number exactly as written in the claim that RESULT reproduces>",
 "n_used": <number of rows or individuals the computation is based on, after filtering>,
 "table": "<table id or empty>", "quantity": "what RESULT is, in a few words",
 "code": "python code", "reason": "why not computable (if so)"}
RESULT must be on the same scale as the reported number (a percentage as a percentage).
If a category column has a control level (Normal, Control, Healthy), filter it out for claims about patients or cases."""

# the catalogue sent to the model; ~14 000 characters keep the prompt inside a 16k-token local context (Ollama)
CATALOGUE_MAX_CHARS = 14_000
_STOP = {"the", "and", "for", "with", "was", "were", "are", "than", "that", "this", "from", "had", "has", "have",
         "not", "all", "our", "who", "which", "between", "into", "per", "but", "its", "their", "these", "those"}


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if len(w) >= 3 and w not in _STOP}


def _relevance(t: Table, claim_words: set[str]) -> int:
    """How many words of the claim appear in the table's name and column names."""
    name = (t.id + " " + " ".join(str(h) for h in t.header)).lower()
    return sum(1 for w in claim_words if w in name)


def _describe(t: Table, rows: int) -> str:
    head = [h[:40] for h in t.header[:30]]
    sample = [[(str(c)[:25] if c != "" else "") for c in r[:30]] for r in t.rows[:rows]]
    cats = []
    for j, h in enumerate(t.header[:30]):  # category columns: their values and counts, so filters are right
        vals = [r[j] for r in t.rows if j < len(r) and isinstance(r[j], str) and r[j]]
        if vals and len(set(vals)) <= 12 and len(set(vals)) < len(vals):
            cats.append(f"{h[:40]}: " + ", ".join(f"{v[:25]} {n}" for v, n in Counter(vals).most_common(12)))
    return (f'TABLES["{t.id}"]: {len(t.rows)} rows; columns {head}; first rows {sample}'
            + (f"; category counts {{{'; '.join(cats)}}}" if cats else ""))


def catalogue(b: DataBundle, claim: str = "", max_tables: int = 60, rows: int = 3,
              max_chars: int = CATALOGUE_MAX_CHARS) -> str:
    """The tables most related to the claim first (claim words in sheet and column names), cut at max_chars."""
    cw = _words(claim)
    ranked = sorted(enumerate(b.tables[:max_tables]), key=lambda it: (-_relevance(it[1], cw), it[0]))
    out: list[str] = []
    used = 0
    for _, t in ranked:
        entry = _describe(t, rows)
        room = max_chars - used - 40  # 40: room for the "N more tables omitted" line
        if not out and len(entry) > room:  # the best table alone is too long: keep its start
            entry = entry[:max(room, 200)]
        elif len(entry) + 1 > room:
            continue  # does not fit; a shorter, less related table may still
        out.append(entry)
        used += len(entry) + 1
    omitted = len(ranked) - len(out) + max(0, len(b.tables) - max_tables)
    if omitted:
        out.append(f"{omitted} more tables omitted")
    return "\n".join(out)


_CONTROL_LEVELS = {"normal", "normals", "control", "controls", "healthy", "healthy control", "healthy controls"}
_PATIENT_WORDS = re.compile(r"\b(patients|cases|cancers|tumors|tumours)\b", re.I)


def _unexcluded_controls(claim: str, code: str, tables: list[Table]) -> str:
    """A claim about patients computed over a table that also holds controls, by code that never names the
    control level nor its column: the controls were counted with the patients. Returns the column, or ''."""
    if not _PATIENT_WORDS.search(claim):
        return ""
    low = code.lower()
    for t in tables:
        for j, h in enumerate(t.header):
            vals = {str(r[j]).strip() for r in t.rows if j < len(r) and isinstance(r[j], str) and r[j].strip()}
            levels = {v for v in vals if v.lower() in _CONTROL_LEVELS}
            if not levels or len(vals) > 50:
                continue
            if any(v.lower() in low for v in levels) or (str(h).strip() and str(h).strip().lower() in low):
                continue
            return f"{t.id}: {h}"
    return ""


def safe(code: str) -> str | None:
    """None if the code passes the whitelist, else the reason it does not."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"syntax error: {e}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(a.name.split(".")[0] not in ALLOWED_IMPORTS for a in node.names):
                return "imports a module outside the whitelist"
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                return "imports a module outside the whitelist"
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            return f"uses {node.id}"
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            return "uses a dunder attribute"
    return None


def _reads_tables(code: str) -> bool:
    """The computation must take its numbers from TABLES; `RESULT = (812 - 7) / 812` reproduces nothing."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    return any(isinstance(n, ast.Name) and n.id == "TABLES" for n in ast.walk(tree))


_RUNNER = """
import json, sys
class _T(dict):
    __getattr__ = dict.__getitem__


TABLES = {k: _T(v) for k, v in json.load(open(sys.argv[1], encoding="utf-8")).items()}


def num(x):
    try:
        return float(str(x).replace(",", "").rstrip("%"))
    except ValueError:
        return None

code = open(sys.argv[2], encoding="utf-8").read()
safe_builtins = {k: __builtins__.__dict__[k] if hasattr(__builtins__, "__dict__") else __builtins__[k]
                 for k in ("abs","all","any","bool","dict","enumerate","filter","float","int","len","list","map",
                           "max","min","range","round","set","sorted","str","sum","tuple","zip","isinstance",
                           "ValueError","TypeError","ZeroDivisionError","KeyError","IndexError","Exception",
                           "__import__","print","reversed","divmod","pow","frozenset")}
g = {"__builtins__": safe_builtins, "TABLES": TABLES, "num": num}
exec(compile(code, "<analysis>", "exec"), g)
r = g.get("RESULT")
print(json.dumps({"result": float(r) if isinstance(r, (int, float)) else None}))
"""


def run_code(code: str, tables: list[Table], timeout: int = 30) -> tuple[float | None, str]:
    why = safe(code)
    if why:
        return None, f"code rejected ({why})"
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        (tp / "tables.json").write_text(json.dumps({t.id: {"header": t.header, "rows": t.rows} for t in tables}),
                                        encoding="utf-8")
        (tp / "code.py").write_text(code, encoding="utf-8")
        (tp / "runner.py").write_text(_RUNNER, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", str(tp / "runner.py"), str(tp / "tables.json"),
                                str(tp / "code.py")], cwd=tmp, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None, f"did not finish within {timeout}s"
        if r.returncode != 0:
            return None, "error: " + (r.stderr.strip().splitlines() or ["?"])[-1][:200]
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])["result"], ""
        except Exception:
            return None, "no numeric RESULT"


def recompute(claim: str, b: DataBundle, llm: LLM) -> dict | None:
    """{"status": reproduced|differs|not computable|failed, "value", "reported", "table", "quantity", "code", "detail"}"""
    nums = [n for n in claim_numbers(claim) if not (n[1] == 0 and not n[2] and abs(n[0]) < 10)]
    if not nums or not b.tables:
        return None
    try:
        ans = llm.complete_json(SYSTEM, f"Claim: {claim}\n\nTables:\n{catalogue(b, claim)}", max_tokens=1500)
    except Exception as e:
        warn(f"recompute: {e}")
        return None
    if not isinstance(ans, dict):
        return None
    if not ans.get("computable"):
        return {"status": "not computable", "detail": str(ans.get("reason", ""))[:300]}
    code = str(ans.get("code", ""))
    wanted = [t for t in b.tables if t.id in code] or [t for t in b.tables if t.id == ans.get("table")]
    if not wanted:
        return {"status": "failed", "detail": "the code names no table of this paper", "code": code}
    if not _reads_tables(code):
        return {"status": "failed", "detail": "the code does not read the data (it only restates the paper's numbers)",
                "code": code}
    value, err = run_code(code, wanted)
    base = {"table": ", ".join(t.id for t in wanted), "quantity": str(ans.get("quantity", ""))[:200], "code": code}
    if value is None:
        return {"status": "failed", "detail": err, **base}
    if _unexcluded_controls(claim, code, wanted):  # e.g. CancerSEEK: medians over cancers and Normal rows together
        return {"status": "failed", "detail": "plan mismatch: did not exclude controls", **base}
    target = str(ans.get("reported", "")).strip()
    tn = claim_numbers(target)
    if not tn or not any(abs(tn[0][0] - n[0]) < 1e-9 for n in nums):
        return {"status": "failed", "detail": "the model did not say which number of the claim it recomputes", **base}
    v, dec, pct, shown = next(n for n in nums if abs(tn[0][0] - n[0]) < 1e-9)
    n_used = ans.get("n_used")
    populations = {n[0] for n in claim_numbers(claim) if n[1] == 0 and not n[2] and n[0] >= 10}
    if isinstance(n_used, (int, float)) and populations and n_used not in populations and             re.search(r"\b(patients|participants|subjects|individuals|controls|cases|people|samples)\b", claim, re.I):
        plan_mismatch = f"computed over {n_used:g} rows, but the claim's population is {sorted(populations)}"
    else:
        plan_mismatch = ""
    tol = 0.5 * 10 ** -dec + 1e-9
    if abs(value - v) <= tol or (pct and abs(100 * value - v) <= tol) or (not pct and v <= 1 and abs(value / 100 - v) <= tol):
        return {"status": "reproduced", "value": value, "reported": shown, **base}
    if abs(value - v) > 0.5 * max(abs(v), 1e-9) and not (pct and abs(100 * value - v) <= 0.5 * abs(v)):
        # an order-of-magnitude miss is more likely a wrong computation than a wrong paper
        return {"status": "failed", "detail": f"recomputed {value:.4g} for {shown}: too far apart to be the same quantity",
                **base}
    if plan_mismatch:  # a different denominator: the computation answered another question
        return {"status": "failed", "detail": f"plan mismatch: {plan_mismatch}", **base}
    return {"status": "differs", "value": value, "reported": shown, **base,
            "detail": f"recomputed {value:.4g}, the paper reports {shown}"}
