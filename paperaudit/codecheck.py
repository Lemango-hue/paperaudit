"""The authors' code against what the paper says it did.

A model reads the paper's methods (sentences numbered) and the code the folder holds or the paper cites (lines
numbered), and lists where they agree and where they differ: the test, the model, the filters and exclusions, the
thresholds, the sample. Each point must quote words of one numbered sentence of the paper and the exact text of a
numbered line of a code file; both quotes are found again before the point is kept (a point that cannot be traced to
the two places is dropped). A difference is reported as a question for the authors, never as a verdict on a claim:
supplied code may be a later or a partial version of what was run.
"""

from __future__ import annotations

import re
from pathlib import Path

from .citecheck import norm
from .ingest import Document, Kind
from .llm import LLM, warn

CODE_SYSTEM = """You compare a scientific paper's methods with the authors' own code.

You get the paper's methods and results sentences, each with an id ("p4.s12"), and the code files, each line numbered
("12| model <- glm(...)"). List concrete points where the code and the paper AGREE or DIFFER on what was done: the
statistical test or model and its family/link, covariates and adjustments, filters and exclusions (who or what is
dropped), thresholds and cut-offs, transformations (log, standardisation), sample sizes, random seeds and numbers of
iterations, the outcome definition. Only points you can see in both texts. Not style, comments, plotting or file
handling. A difference is real only if the code computes something other than what the sentence says it computed;
code that only draws a figure from saved results agrees or differs with nothing.

Every point must quote 4 to 25 words copied exactly from ONE paper sentence (its id), and the exact text of ONE code
line (its file and line number). At most 6 differences and 6 agreements; fewer is better than weak ones.

For each difference give "paper_says" and "code_does", each a few words naming the two different things (for
example "two-sided t-test" / "Wilcoxon rank-sum test"); if, looking again, they are the same thing, it is not a
difference: leave it out.

Answer with JSON only:
{"differ": [{"what": "one sentence", "paper_says": "...", "code_does": "...", "sid": "p..", "paper_quote": "...", "file": "...", "line": 12, "code_quote": "..."}],
 "agree": [{"what": "one sentence", "sid": "p..", "paper_quote": "...", "file": "...", "line": 12, "code_quote": "..."}]}"""

MAX_CODE_CHARS = 60_000
MAX_PAPER_CHARS = 40_000
_SKIP_LINE = re.compile(r"^\s*(?:#|//|%|$)")


def _code_listing(folder: Path, files: list[str]) -> tuple[str, dict[str, list[str]]]:
    """Numbered lines of the code files (scripts first, notebooks' code cells), within MAX_CODE_CHARS."""
    out, lines_of, used = [], {}, 0
    for rel in files:
        p = folder / rel
        try:
            if p.suffix.lower() == ".ipynb":
                import json

                nb = json.loads(p.read_text(encoding="utf-8", errors="replace"))
                lines = [ln for c in nb.get("cells", []) if c.get("cell_type") == "code"
                         for ln in ("".join(c.get("source", "")) if isinstance(c.get("source"), list)
                                    else str(c.get("source", ""))).splitlines()]
            else:
                lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except (OSError, ValueError):
            continue
        lines_of[rel] = lines
        block = [f"=== {rel} ==="] + [f"{i}| {ln[:200]}" for i, ln in enumerate(lines, 1) if not _SKIP_LINE.match(ln)]
        text = "\n".join(block)
        if used + len(text) > MAX_CODE_CHARS:
            text = text[: max(0, MAX_CODE_CHARS - used)] + "\n[... cut ...]"
        out.append(text)
        used += len(text)
        if used >= MAX_CODE_CHARS:
            break
    return "\n\n".join(out), lines_of


def _paper_listing(doc: Document) -> str:
    keep = ("methods", "results", "body", "supplementary")
    out, used = [], 0
    for s in doc.sentences:
        if s.kind != Kind.TEXT or s.section not in keep:
            continue
        line = f"[{s.id}] ({s.section}) {s.text}"
        used += len(line)
        if used > MAX_PAPER_CHARS:
            break
        out.append(line)
    return "\n".join(out)


def _grounded(p: dict, sents: dict, lines_of: dict[str, list[str]]) -> dict | None:
    sid, pq = str(p.get("sid", "")), str(p.get("paper_quote", ""))
    f, cq = str(p.get("file", "")).strip(), str(p.get("code_quote", ""))
    s = sents.get(sid)
    if not s or len(norm(pq)) < 12 or norm(pq) not in norm(s.text):
        return None
    lines = lines_of.get(f)
    if lines is None:  # the model may drop the folder part of the path
        f = next((k for k in lines_of if k.endswith("/" + f) or Path(k).name == Path(f).name), "")
        lines = lines_of.get(f)
    if not lines or len(norm(cq)) < 6:
        return None
    try:
        ln = int(p.get("line"))
    except (TypeError, ValueError):
        ln = 0
    near = [i for i in range(max(1, ln - 3), min(len(lines), ln + 3) + 1) if norm(cq) in norm(lines[i - 1])]
    if not near:  # the right text at another line: take its real line number
        near = [i for i, x in enumerate(lines, 1) if norm(cq) in norm(x)][:1]
    if not near:
        return None
    return {"what": str(p.get("what", "")).strip(), "sid": sid, "paper_quote": pq.strip(), "file": f,
            "line": near[0], "code_quote": lines[near[0] - 1].strip()[:200]}


def code_against_methods(llm: LLM | None, doc: Document, folder: Path, code_files: list[str], pid: str,
                         paper_rel: str) -> dict | None:
    """{"differ": [...], "agree": [...], "files": [...], "dropped": n}, each point with a paper citation and a code
    citation, or None (no model, no code, or the model failed)."""
    if llm is None or not code_files:
        return None
    files = sorted(code_files, key=lambda r: (r.startswith("fetched/"), r.lower().endswith(".ipynb"), r))
    listing, lines_of = _code_listing(folder, files)
    if not listing.strip():
        return None
    user = f"PAPER: {doc.title}\n\nPAPER SENTENCES:\n{_paper_listing(doc)}\n\nCODE:\n{listing}"
    model = getattr(llm, "second", None) or llm  # the stronger second-opinion model when there is one
    try:
        r = model.complete_json(CODE_SYSTEM, user, max_tokens=5000)
    except Exception as e:
        warn(f"code against methods failed for {pid}: {type(e).__name__}: {str(e)[:120]}")
        return None
    if not isinstance(r, dict):
        return None
    from .dossier import cite_sentence

    sents = {s.id: s for s in doc.sentences}
    out = {"by": getattr(model, "name", "").replace("anthropic:", ""), "differ": [], "agree": [],
           "files": list(lines_of), "dropped": 0}
    for kind in ("differ", "agree"):
        for p in (r.get(kind) or [])[:6]:
            g = _grounded(p, sents, lines_of) if isinstance(p, dict) else None
            if g is not None and kind == "differ":
                ps, cd = str(p.get("paper_says", "")).strip(), str(p.get("code_does", "")).strip()
                same_numbers = (set(re.findall(r"\d+(?:\.\d+)?", ps))
                                and set(re.findall(r"\d+(?:\.\d+)?", ps)) <= set(re.findall(r"\d+(?:\.\d+)?", cd))
                                and not re.search(r"[a-z]{4,}", re.sub(r"\d|epochs?|iterations?|runs?|n_\w+", "", ps)))
                if (not ps or not cd or norm(ps) == norm(cd) or norm(ps) in norm(cd) or norm(cd) in norm(ps)
                        or same_numbers):  # "200 epochs" / "n_epochs=200 in the loop": the same thing
                    g = None  # no two different things named: not a difference
                else:
                    g["paper_says"], g["code_does"] = ps[:120], cd[:120]
            if g is None:
                out["dropped"] += 1
                continue
            g["paper_cite"] = cite_sentence(pid, doc, g["sid"], paper_rel)
            g["code_cite"] = f"[{pid} · {g['file']} · line {g['line']}]"
            out[kind].append(g)
    return out
