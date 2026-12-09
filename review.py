"""Review a whole collection with one command.

    python review.py <collection_dir> [--out out/] [--llm auto|anthropic|openai|ollama|none] [--model ...]

<collection_dir> holds one folder per paper (paper.pdf, data/, supplements/, code, README.md).
A folder of bare PDFs also works: each PDF is reviewed as its own paper.

Writes, for every paper, out/<paper_id>/dossier.md and dossier.json, then out/collection_summary.md / .json
and out/run_details.json (models, time per paper, estimated cost). A paper that fails still gets a dossier.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import traceback
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paperaudit.citecheck import check_dossier  # noqa: E402
from paperaudit import runcode  # noqa: E402
from paperaudit.collection import collection_markdown, summarize_collection  # noqa: E402
from paperaudit.collection import status_counts as claim_status_counts  # noqa: E402
import paperaudit.dossier as dossier_mod  # noqa: E402
import paperaudit.fetch as fetch_mod  # noqa: E402
from paperaudit.dossier import _empty, _is_companion, find_paper, review_paper, to_markdown  # noqa: E402
from paperaudit.html import md_to_html  # noqa: E402
import paperaudit.llm as llm_mod  # noqa: E402
from paperaudit.llm import make_llm  # noqa: E402


NO_PAPER = "no readable paper file found"
# sub-folders that belong to one paper (its data, supplements, code), never papers of their own
PAPER_PARTS = {"data", "datasets", "raw_data", "source_data", "processed", "raw", "extended_data", "si",
               "supplements", "supplement", "supplementary", "supplementary_materials", "code", "src", "scripts",
               "figures", "tables", "notebooks"}


def _is_part(s: Path) -> bool:
    """data/, Supplementary Materials/, Extended-Data/, si/ ...: a part of one paper (any supplement* folder too)."""
    n = s.name.lower().strip().replace(" ", "_").replace("-", "_")
    return n in PAPER_PARTS or n.startswith("supplement")


# files our own runs write at the top of out/: a folder holding one is an earlier output, never a paper
OUR_OUTPUT = ("collection_summary.md", "run_details.json")


def _visible_dirs(root: Path, skip: frozenset = frozenset()) -> list[Path]:
    """Sub-folders that may be papers: not hidden, not the --out folder of this run (skip), not an earlier output."""
    return sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))
                  and p.resolve() not in skip and not any((p / f).exists() for f in OUR_OUTPUT))


# .md/.txt files that sit beside papers without being one (a README, notes, a licence, a to-do list)
NOT_PAPER_TEXT = ("readme", "notes", "note", "todo", "license", "licence", "changelog", "citation", "contributing",
                  "requirements", "manifest", "sources")


def _not_paper_text(p: Path) -> bool:
    return p.suffix.lower() in (".md", ".txt") and p.stem.lower().startswith(NOT_PAPER_TEXT)


def paper_file(f: Path) -> Path | None:
    """find_paper(f), except that a README / notes / licence text alone never counts as a paper: None then."""
    p = find_paper(f)
    if p is None or not _not_paper_text(p):
        return p
    return next((q for e in ("*.md", "*.txt") for q in sorted(f.glob(e)) if not _not_paper_text(q)), None)


def _has_paper(s: Path) -> bool:
    """The folder itself holds a paper: what find_paper would read, not counting a loose readme/notes file."""
    return paper_file(s) is not None


# files that look like an article the review cannot read (a PDF anywhere in the folder counts too)
ARTICLE_LIKE = (".pdf", ".docx", ".doc", ".odt", ".rtf", ".html", ".htm", ".tex", ".epub")


def _unreadable_article(s: Path) -> bool:
    return any(p.is_file() and p.suffix.lower() in ARTICLE_LIKE for p in s.rglob("*"))


def _is_paper_folder(s: Path) -> bool:
    """A folder of a flat collection that gets a dossier: it has a readable paper, or (not data/, figures/, ...) it
    holds something that looks like an article it cannot read; never one that is empty or holds only a README."""
    return _has_paper(s) or (not _is_part(s) and _unreadable_article(s))


def _is_wrapper(s: Path, skip: frozenset = frozenset()) -> bool:
    """A folder that only holds paper folders (e.g. the unzipped archive): it has no paper of its own and at least
    one sub-folder (not data/, supplements/, ...) has a paper or is itself a wrapper."""
    if _has_paper(s):
        return False
    return any(_has_paper(k) or _is_wrapper(k, skip) for k in _visible_dirs(s, skip) if not _is_part(k))


def _wrappers(subs: list[Path], skip: frozenset = frozenset()) -> list[Path]:
    """The sub-folders to go down into, or [] when the sub-folders are the papers themselves.

    Wrappers are descended only when no sibling that is not a wrapper has paper content (a paper of its own, or a
    PDF anywhere inside); siblings without a paper (notes/, an extra folder of a Kaggle dataset) are then left out.
    Otherwise the collection is flat and every sub-folder that _is_paper_folder is reviewed."""
    wraps = [s for s in subs if _is_wrapper(s, skip)]
    if not wraps or any(_has_paper(s) or any(s.rglob("*.pdf")) for s in subs if s not in wraps):
        return []
    return wraps


def _merge_wrappers(wraps: list[Path], out: Path | None = None) -> tuple[Path, list[Path]]:
    """Several wrappers side by side: their paper folders are copied into one scratch collection (names that clash
    get the wrapper's name in front), with their sources.csv rows merged, so that every paper has one parent."""
    import csv

    tmp = Path(tempfile.mkdtemp(prefix="collection_"))
    rows: list[dict] = []
    for w in wraps:
        wroot, fs = paper_folders(w, out)
        src = read_sources(wroot)
        for f in fs:
            name = f.name if not (tmp / f.name).exists() else f"{w.name}__{f.name}"
            shutil.copytree(f, tmp / name)
            rows += [{**r, "file": name + k[len(f.name):]} for k, r in src.items() if k.split("/", 1)[0] == f.name]
    if rows:
        cols = list(dict.fromkeys(c for r in rows for c in r if c))
        with (tmp / "sources.csv").open("w", encoding="utf-8", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            wr.writeheader()
            wr.writerows(rows)
    return tmp, sorted(p for p in tmp.iterdir() if p.is_dir())


def paper_folders(root: Path, out: Path | None = None) -> tuple[Path, list[Path]]:
    """One folder per paper. A sub-folder with a readable paper counts; one without gets an empty dossier only if it
    holds something that looks like an article it cannot read (a scanned PDF, .docx, .html, .tex ...), never when it
    is empty, holds only a README/notes, or is a part (data/, figures/ ...). Earlier outputs of this tool and the
    --out folder (`out`) are never papers. A root with no PDF of its own whose paper folders sit inside one wrapper
    folder (the unzipped archive, a Kaggle dataset) is reviewed from that wrapper; sibling folders without a paper are
    then left out. Several wrappers are merged into one scratch collection. A root with two or more bare PDFs that are
    not supplements is a collection of bare PDFs: each is wrapped into its own folder (in a scratch copy)."""
    root = Path(root).resolve()  # "." or ".." must give folders with a real name (the paper_id, the out/ folder)
    skip = frozenset({Path(out).resolve()}) if out is not None else frozenset()
    subs = _visible_dirs(root, skip)
    loose = sorted(root.glob("*.pdf"))
    own = [p for p in loose if not _is_companion(p.stem)]  # not a supplement, appendix or correction
    if subs and all(_is_part(s) for s in subs) and paper_file(root) is not None and len(own) < 2:
        return root.parent, [root]  # the folder given is itself one paper (paper.pdf + data/ + supplements/)
    if not loose:
        wraps = _wrappers(subs, skip)
        if len(wraps) == 1:
            return paper_folders(wraps[0], out)
        if wraps:
            return _merge_wrappers(wraps, out)
        return root, [s for s in subs if _is_paper_folder(s)]
    tmp = Path(tempfile.mkdtemp(prefix="collection_"))
    for pdf in loose:
        d = tmp / pdf.stem
        d.mkdir()
        shutil.copy2(pdf, d / "paper.pdf")
    for s in subs:  # data/, figures/ ... beside bare PDFs belong to no one paper: never reviewed as a paper (as v12)
        if not _is_part(s) and _is_paper_folder(s):
            shutil.copytree(s, tmp / s.name)
    return tmp, sorted(p for p in tmp.iterdir() if p.is_dir())


def read_sources(root: Path) -> dict:
    """The collection manifest (sources.csv: file, material_type, source_url, description), if present."""
    import csv

    for p in (root / "sources.csv", root.parent / "sources.csv"):
        if p.exists():
            try:
                return {r["file"].replace("\\", "/"): r for r in csv.DictReader(p.open(encoding="utf-8-sig")) if r.get("file")}
            except Exception:
                return {}
    return {}


def _atomic_write(path: Path, text: str) -> None:
    """Write to a temp file and rename: a killed run never leaves a half-written dossier."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


OPEN_SECTIONS = ("Summary", "Expert assessment", "Recommendation")  # the others start folded in the HTML


def write_dossier(out: Path, f: Path, d: dict) -> None:
    dst = out / f.name
    dst.mkdir(parents=True, exist_ok=True)
    md = to_markdown(d)
    _atomic_write(dst / "dossier.md", md)
    try:  # every citation of the HTML opens the page (words marked) or the data rows it points at
        from paperaudit.evidence import Evidence

        ev = Evidence(f, dst, d.get("_doc"), d.get("paper_file") or "paper.pdf")
        page = md_to_html(ev.annotate(md), f"Review dossier — {f.name}", evidence=ev.items, fold=OPEN_SECTIONS)
    except Exception as e:
        print(f"  evidence viewer skipped for {f.name} ({type(e).__name__}: {e})", file=sys.stderr)
        page = md_to_html(md, f"Review dossier — {f.name}", fold=OPEN_SECTIONS)
    _atomic_write(dst / "dossier.html", page)
    stats = d.get("data_and_code_check", {}).get("statistics", [])
    if any(s.get("_code") for s in stats):  # stand-alone scripts that redo each statistic
        (dst / "reproduction").mkdir(exist_ok=True)
        for s in stats:
            if s.get("_code") and s.get("script"):
                _atomic_write(dst / s["script"], s["_code"])
    clean = {k: v for k, v in d.items() if not k.startswith("_")}
    clean = json.loads(json.dumps(clean, default=str))
    for s in clean.get("data_and_code_check", {}).get("statistics", []):
        s.pop("_code", None)
    _atomic_write(dst / "dossier.json", json.dumps(clean, indent=2, ensure_ascii=False))


def _refresh_status(d: dict) -> dict:
    """dossier.refresh_status(d), if this version of the package has it: recomputes status, status_counts and the
    status table from the citation-checked dossier. Missing or failing, the dossier is kept as it is."""
    refresh = getattr(dossier_mod, "refresh_status", None)
    if not callable(refresh):
        return d
    try:
        r = refresh(d)
    except Exception as e:
        print(f"  refresh_status failed for {d.get('paper_id', '?')} ({type(e).__name__}: {e}); status kept",
              file=sys.stderr)
        return d
    return r if isinstance(r, dict) and "claims" in r and "paper_id" in r else d


def review_one(f: Path, llm, a, sources: dict) -> dict:
    if paper_file(f) is None:  # a folder of the collection with nothing to read still gets a dossier
        d = _empty(f.name, NO_PAPER)
        d["citation_check"] = {"checked": 0, "confirmed": 0, "page_corrected": 0, "unresolved": []}
        d["judged_by"] = "rules"
        return d
    try:
        d = review_paper(f, llm=llm, max_claims=a.max_claims, workers=a.workers, run_code=not a.no_run_code,
                         sources=sources, max_recompute=a.max_recompute)
    except Exception as e:  # never leave a paper without a dossier
        traceback.print_exc()
        d = _empty(f.name, f"the review failed ({type(e).__name__}: {e})")
    try:  # every citation is opened again in the source files before the dossier is written
        d["citation_check"] = check_dossier(d, f)
    except Exception as e:
        d["citation_check"] = {"checked": 0, "confirmed": 0, "page_corrected": 0,
                               "unresolved": [], "error": f"{type(e).__name__}: {e}"}
    d = _refresh_status(d)  # the status follows the citation check; the dossier files are written after this
    d["judged_by"] = getattr(llm, "name", "rules") if llm else "rules"
    return d


def write_collection(out: Path, dossiers: list[dict], root: Path, llm, sources: dict,
                     folders: dict | None = None) -> None:
    try:
        s = summarize_collection(dossiers, root, llm, sources, folders=folders)
    except Exception as e:  # the collection summary must exist even if the comparison step fails
        traceback.print_exc()
        s = {"papers": [d["paper_id"] for d in dossiers], "shared_data": [], "shared_authors": [],
             "findings_compared": [], "further_evidence_needed": [],
             "recommendations": {d["paper_id"]: d["recommendation"]["decision"] for d in dossiers},
             "error": f"{type(e).__name__}: {e}"}
    cmd = collection_markdown(s)
    _atomic_write(out / "collection_summary.md", cmd)
    _atomic_write(out / "collection_summary.html", md_to_html(cmd, "Collection summary"))
    _atomic_write(out / "collection_summary.json", json.dumps(s, indent=2, ensure_ascii=False))


_MACHINE: dict = {}


def machine() -> dict:
    """Where the run happened (standard library only), read once per process."""
    if not _MACHINE:
        _MACHINE.update({"python": platform.python_version(), "platform": platform.platform(),
                         "cpu": platform.processor() or platform.machine(), "cpu_count": os.cpu_count()})
    return dict(_MACHINE)


CLAIM_STATUSES = ("VERIFIED", "CONTRADICTED", "CANNOT BE ASSESSED")


def status_counts(out: Path, folders: list) -> dict:
    """Claims per status, read back from the written dossier.json files; empty when the dossiers carry no status."""
    counts: dict[str, int] = {}
    for f in folders:
        try:
            claims = json.loads((out / f.name / "dossier.json").read_text(encoding="utf-8")).get("claims", [])
        except Exception:
            continue
        for c in claims:
            s = c.get("status") if isinstance(c, dict) else None
            if s:
                counts[s] = counts.get(s, 0) + 1
    if not counts:
        return {}
    return {**{s: counts.pop(s, 0) for s in CLAIM_STATUSES}, **counts}


def write_details(out: Path, llm, backend: str, folders: list, t0: float, per_paper: list, dossiers: list,
                  extra: dict) -> None:
    usage = getattr(llm, "usage", None) or {}
    details = {"started_at": datetime.fromtimestamp(t0).astimezone().isoformat(timespec="seconds"), **machine(),
               "backend": backend, "backend_note": llm_mod.BACKEND_NOTE,
               "model_switched_off": getattr(llm, "disabled_reason", "") if llm else "",
               "papers": len(folders), "total_seconds": round(time.time() - t0, 1),
               "per_paper": per_paper, "llm_usage": usage, "usage_by_step": getattr(llm, "by_step", {}) if llm else {},
               "referee_usage": {"model": getattr(getattr(llm, "referee", None), "name", ""),
                                 **(getattr(getattr(llm, "referee", None), "usage", None) or {}),
                                 "by_step": getattr(getattr(llm, "referee", None), "by_step", {})} if llm else {},
               "second_opinion_usage": ({"model": sc2.name, **(getattr(sc2, "usage", None) or {})}
                                        if (sc2 := getattr(llm, "second", None)) else {}),
               "expert_fallback_usage": ({"model": fb.name, **(getattr(fb, "usage", None) or {})}
                                         if (fb := getattr(getattr(llm, "inner", llm), "senior_fallback", None)) else {}),
               "citations": {"checked": sum(d.get("citation_check", {}).get("checked", 0) for d in dossiers),
                             "confirmed": sum(d.get("citation_check", {}).get("confirmed", 0) for d in dossiers)},
               "estimated_cost_usd": round(getattr(llm, "cost", lambda: 0.0)(), 4) if llm else 0.0, **extra}
    sc = status_counts(out, folders)
    if sc:
        details["claim_status"] = sc
    details["papers_without_readable_file"] = [f.name for f in folders if paper_file(f) is None]
    _atomic_write(out / "run_details.json", json.dumps(details, indent=2))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("collection", nargs="?", help="folder with one sub-folder per paper")
    ap.add_argument("--selftest", action="store_true", help="build a tiny collection, review it, check the output")
    ap.add_argument("--out", default="out")
    ap.add_argument("--llm", default="auto")
    ap.add_argument("--model", default=None)
    ap.add_argument("--max-claims", type=int, default=15)
    ap.add_argument("--workers", type=int, default=4, help="claims of one paper checked at once")
    ap.add_argument("--paper-workers", type=int, default=3, help="papers reviewed at once by an API model")
    ap.add_argument("--no-run-code", action="store_true", help="do not execute the papers' Python scripts")
    ap.add_argument("--no-fetch", action="store_true",
                    help="do not fetch the public data, code and supplements a paper cites when its folder lacks them")
    ap.add_argument("--max-recompute", type=int, default=15, help="claims per paper whose numbers are recomputed (every main claim with numbers)")
    ap.add_argument("--time-budget", type=float, default=0,
                    help="minutes for the model pass; papers it does not reach keep their rule-based dossier")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.collection:
        ap.error("give the collection folder (or --selftest)")

    root, folders = paper_folders(Path(a.collection), Path(a.out))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        llm = make_llm(a.llm, a.model)
    except Exception as e:  # never let the model setup stop the run
        print(f"model setup failed ({type(e).__name__}: {e}); continuing with rules", file=sys.stderr)
        llm = None
    backend = getattr(llm, "name", "rules") if llm else "rules"
    print(f"{len(folders)} paper(s) in {a.collection} · backend: {backend}", flush=True)

    sources = read_sources(root)
    t0 = time.time()
    # the public data, code and supplements a paper cites, when its folder lacks them (rule 5(a)(ii)): a copy of
    # the folder with fetched/ added is reviewed; the fetched files are kept beside the dossier so citations open
    fetch_secs = 0.0
    copies: set = set()
    if not a.no_fetch and fetch_mod.enabled():
        scratch = fetch_mod.scratch_dir()
        with ThreadPoolExecutor(max_workers=4) as ex:  # repositories answer slowly at times: papers side by side
            staged = list(ex.map(lambda f: fetch_mod.stage(f, scratch)[0], folders))
        for f, f2 in zip(folders, staged):
            if (f2 / "fetched").is_dir():
                dst = out / f.name / "fetched"
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(f2 / "fetched", dst)
        copies = {f2 for f, f2 in zip(folders, staged) if f2 != f}  # scratch copies made for the review
        folders = staged
        fetch_secs = round(time.time() - t0, 1)
    # the authors' own R and Python scripts are run (each in a scratch copy, with a time limit) and what they print
    # is kept as evidence; the review then reads a copy of the folder with ran/ added, never the given folder
    run_secs = 0.0
    if not a.no_run_code and runcode.enabled() and any(runcode.scripts(f) for f in folders):
        t_run = time.time()
        scratch_run = Path(tempfile.mkdtemp(prefix="paperaudit_run_"))

        def run_one(f: Path) -> Path:
            if not runcode.scripts(f):
                return f
            f2 = f if f in copies else scratch_run / f.name  # never write into the folder the review was given
            if f2 != f:
                shutil.copytree(f, f2, dirs_exist_ok=True)
            try:
                runcode.run_folder(f2, run_python=True)
            except Exception as e:  # never let the authors' code stop the review
                print(f"  running the code of {f.name} failed ({type(e).__name__}: {e})", file=sys.stderr)
            if (f2 / runcode.RUN_DIR).is_dir():
                dst = out / f.name / runcode.RUN_DIR
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(f2 / runcode.RUN_DIR, dst)
            return f2

        with ThreadPoolExecutor(max_workers=4) as ex:
            folders = list(ex.map(run_one, folders))
        run_secs = round(time.time() - t_run, 1)
        print(f"  ran the authors' scripts in {run_secs:.0f}s", flush=True)
    where = {f.name: f for f in folders}
    by_name: dict[str, dict] = {}
    per_paper: list[dict] = []

    def record(f: Path, d: dict, secs: float) -> None:
        by_name[f.name] = d
        write_dossier(out, f, d)
        v = claim_status_counts(d)  # the statuses the dossier shows, not the internal verdicts
        per_paper[:] = [p for p in per_paper if p["paper"] != f.name] + [
            {"paper": f.name, "seconds": round(secs, 1), "claims": len(d["claims"]), "claim_status": v,
             "recommendation": d["recommendation"]["decision"], "judged_by": d.get("judged_by", "rules")}]
        print(f"  {f.name}: {len(d['claims'])} claims {v} -> {d['recommendation']['decision']} "
              f"[{secs:.0f}s, {d.get('judged_by', 'rules')}]", flush=True)

    # pass 1 (always): rules. A complete, valid set of dossiers exists within a minute or two, whatever happens next.
    for f in folders:
        t = time.time()
        record(f, review_one(f, None, a, sources), time.time() - t)
    passes = {"fetch": fetch_secs, "run_code": run_secs, "rules": round(time.time() - t0 - fetch_secs - run_secs, 1)}
    if llm is None:
        write_collection(out, [by_name[f.name] for f in folders], root, None, sources, where)
        write_details(out, None, backend, folders, t0, per_paper, list(by_name.values()), {"pass_seconds": passes})
        print(f"done in {time.time() - t0:.1f}s -> {out}/ (collection_summary.md, run_details.json)")
        return 0
    write_collection(out, [by_name[f.name] for f in folders], root, None, sources, where)
    write_details(out, llm, backend, folders, t0, per_paper, list(by_name.values()),
                  {"status": "rules pass done", "pass_seconds": passes})

    # pass 2: the model replaces each dossier, within the time budget; with an API model several papers at once
    # (a local model serves one request at a time: one paper after the other)
    t_model, skipped = time.time(), []
    lock = threading.Lock()

    def model_pass(f: Path) -> None:
        if a.time_budget and time.time() - t_model > 60 * a.time_budget:
            skipped.append(f.name)
            return
        if getattr(llm, "disabled_reason", ""):
            skipped.append(f.name)
            return
        t = time.time()
        d = review_one(f, llm, a, sources)
        with lock:
            record(f, d, time.time() - t)
            write_details(out, llm, backend, folders, t0, per_paper, list(by_name.values()),
                          {"status": f"model pass: {f.name} done",
                           "pass_seconds": {**passes, "model": round(time.time() - t_model, 1)}})

    todo = [f for f in folders if paper_file(f) is not None]  # nothing to read: the empty dossier stands
    n_par = 1 if str(getattr(llm, "name", "")).startswith(("ollama", "hf")) else max(1, a.paper_workers)
    with ThreadPoolExecutor(max_workers=n_par) as ex:
        list(ex.map(model_pass, todo))
    order = {f.name: i for i, f in enumerate(folders)}
    per_paper.sort(key=lambda p: order.get(p["paper"], 0))
    dossiers = [by_name[f.name] for f in folders]
    write_collection(out, dossiers, root, None if getattr(llm, "disabled_reason", "") else llm, sources, where)
    passes["model"] = round(time.time() - t_model, 1)
    write_details(out, llm, backend, folders, t0, per_paper, dossiers,
                  {"status": "complete", "kept_rule_dossier": skipped, "pass_seconds": passes})
    if skipped:
        print(f"kept the rule-based dossier for {len(skipped)} paper(s): {', '.join(skipped)}")
    print(f"done in {time.time() - t0:.1f}s -> {out}/ (collection_summary.md, run_details.json)")
    return 0


def selftest() -> int:
    """Two-paper toy collection (text paper + CSV), reviewed with rules: every section, a caught data conflict."""
    tmp = Path(tempfile.mkdtemp(prefix="paperaudit_selftest_"))
    col = tmp / "collection"
    for name, rate in (("01_trial", "0.62"), ("02_followup", "0.52")):
        p = col / name / "data"
        p.mkdir(parents=True)
        (col / name / "paper.md").write_text(
            "# A trial of drug X\n\n## Abstract\n\nIn 400 patients of the Framingham Heart Study, drug X lowered "
            f"systolic pressure. The response rate was {rate} in the treated group and 0.41 in the placebo group "
            "(P = 0.003).\n\n## Results\n\nThe response rate was 0.52 in the treated group and 0.41 in the placebo "
            "group.\n", encoding="utf-8")
        (p / "response.csv").write_text("group,patients,response_rate\ntreated group,200,0.52\n"
                                        "placebo group,200,0.41\n", encoding="utf-8")
    out = tmp / "out"
    main([str(col), "--out", str(out), "--llm", "none"])
    ok = True
    for name in ("01_trial", "02_followup"):
        md = (out / name / "dossier.md").read_text(encoding="utf-8")
        for h in ("## Summary", "## Main claims", "## Evidence check", "## Data and code check", "## Reporting gaps",
                  "## Questions for the authors", "## Recommendation"):
            ok &= h in md
    d = json.loads((out / "01_trial" / "dossier.json").read_text(encoding="utf-8"))
    ok &= any(c["verdict"] == "Not supported" and "0.62" in c["claim"] for c in d["claims"])
    ok &= (out / "collection_summary.md").exists() and (out / "run_details.json").exists()
    print("SELFTEST", "PASS" if ok else "FAIL", out)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
