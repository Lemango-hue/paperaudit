"""Run the code the authors supplied in a paper's folder, and keep what it prints as evidence.

R scripts (when R is installed) and Python scripts in the folder the review was given are run, each in a scratch copy
of the folder with a time limit; what a script prints is written to `ran/<script>.Rout` (or `.out`) beside the
paper, where it is read like any printed output of the authors' code (see data.read_output_file): a claim's number on
the printed line that names it is cited to that file and line. Code fetched from the internet is never run, and
neither are MATLAB / Stata / SAS files (their runtimes are not free software). Nothing is installed: a script that
needs an R package the machine lacks is reported as such.

    PAPERAUDIT_RUN_CODE=0   do not run anything (the same as --no-run-code)
    PAPERAUDIT_RSCRIPT=...  the Rscript executable, when it is not on PATH or in the usual places
    PAPERAUDIT_R_INSTALL=0  do not install the CRAN packages a script loads (by default they are installed once,
                            from the official CRAN mirror, into paperaudit's own library: PAPERAUDIT_R_LIB)
"""

from __future__ import annotations

import threading

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RUN_DIR = "ran"
MANIFEST = "RUN.json"
PER_SCRIPT = 90      # seconds a script may take
PER_PAPER = 240      # seconds for all the scripts of one paper
MAX_SCRIPTS = 12
_MISSING_R = re.compile(r"there is no package called [‘'\"]([\w.]+)[’'\"]")
_MISSING_PY = re.compile(r"No module named [‘'\"]([\w.]+)[’'\"]")
_RUNNABLE = {".r": "R", ".py": "Python"}
CRAN = "https://cloud.r-project.org"
INSTALL_BUDGET = 600  # seconds spent installing R packages in one run
_install_lock = threading.Lock()
_install_state = {"spent": 0.0, "failed": set()}


def r_library() -> Path:
    """paperaudit's own R package library (the user's R installation is never changed)."""
    p = Path(os.environ.get("PAPERAUDIT_R_LIB") or Path.home() / ".cache" / "paperaudit" / "Rlib")
    p.mkdir(parents=True, exist_ok=True)
    return p


def _r_env() -> dict:
    env = {**os.environ, "MPLBACKEND": "Agg", "LANGUAGE": "en", "LC_ALL": "C", "R_LIBS": str(r_library())}
    env.pop("ANTHROPIC_API_KEY", None)  # the authors' code never sees the reviewer's key
    env.pop("OPENAI_API_KEY", None)
    return env


_BASE_R = {"base", "stats", "utils", "graphics", "grDevices", "methods", "datasets", "grid", "parallel", "splines",
           "tools", "tcltk", "compiler", "stats4"}
_R_DEP = re.compile(r"\b(?:library|require|requireNamespace)\s*\(\s*[\"']?([A-Za-z][\w.]*)[\"']?|"
                    r"\b([A-Za-z][\w.]*)::", re.M)


_INPUT = re.compile(r"[\"']([^\"'\n]{1,200}?\.(?:csv|tsv|txt|xlsx|xls|rds|rdata|rda|json|tif|tiff|dat|sav|dta))[\"']",
                    re.I)


def script_inputs(script: Path) -> set[str]:
    """File names a script reads or writes, as written in it ("data/paramCombos.csv")."""
    try:
        text = script.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return set()
    return {m.replace("\\", "/") for m in _INPUT.findall(text) if not m.startswith(("http:", "https:"))}


def missing_inputs(folder: Path) -> list[str]:
    """Files the supplied scripts name that the folder does not hold anywhere (by file name)."""
    folder = Path(folder)
    have = {p.name.lower() for p in folder.rglob("*") if p.is_file()}
    out = []
    for rel in scripts(folder):
        for name in script_inputs(folder / rel):
            base = Path(name).name
            if re.search(r"[%<>*]", base) or base.lower().endswith((".tif", ".tiff")):
                continue  # a name pattern ("%s_M%d.tif") or an image the script draws, not an input to look for
            if base and base.lower() not in have and base not in out:
                out.append(base)
    return out


def r_dependencies(script: Path) -> set[str]:
    """The packages an R script loads (library(x), require(x), x::f), base packages left out."""
    try:
        text = script.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return set()
    text = "\n".join(ln.split("#", 1)[0] for ln in text.splitlines())  # not the ones in comments
    return {a or b for a, b in _R_DEP.findall(text)} - _BASE_R - {"character.only"}


def install_r_packages(rs: str, pkgs: list[str]) -> list[str]:
    """Install CRAN packages (with their dependencies) into r_library(); returns those now available."""
    if os.environ.get("PAPERAUDIT_R_INSTALL", "1").strip() in ("0", "false", "no"):
        return []
    with _install_lock:
        todo = [p for p in pkgs if re.fullmatch(r"[A-Za-z][\w.]*", p) and p not in _install_state["failed"]]
        if not todo or _install_state["spent"] > INSTALL_BUDGET:
            return []
        lib = r_library().as_posix()
        vec = ", ".join(f"'{p}'" for p in todo)
        code = (f".libPaths(c('{lib}', .libPaths())); options(repos=c(CRAN='{CRAN}')); pk <- c({vec}); "
                f"has <- function(p) suppressWarnings(requireNamespace(p, quietly=TRUE)); "
                f"need <- pk[!vapply(pk, has, logical(1))]; "
                f"if (length(need)) install.packages(need, lib='{lib}', quiet=TRUE); "
                f"cat(pk[vapply(pk, has, logical(1))], sep='\\n')")
        t0 = time.time()
        try:
            r = subprocess.run([rs, "--vanilla", "-e", code], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=max(60, INSTALL_BUDGET - _install_state["spent"]),
                               env=_r_env())
            ok = [x.strip() for x in r.stdout.splitlines() if x.strip() in todo]
        except (subprocess.TimeoutExpired, OSError):
            ok = []
        _install_state["spent"] += time.time() - t0
        _install_state["failed"].update(set(todo) - set(ok))
        return ok


def rscript() -> str | None:
    """The Rscript executable: PAPERAUDIT_RSCRIPT, PATH, or the usual install folders (newest version first)."""
    env = os.environ.get("PAPERAUDIT_RSCRIPT", "").strip()
    if env and Path(env).is_file():
        return env
    found = shutil.which("Rscript")
    if found:
        return found
    pats = [os.path.expandvars(r"%LOCALAPPDATA%\Programs\R\R-*\bin\Rscript.exe"),
            r"C:\Program Files\R\R-*\bin\Rscript.exe", "/usr/local/bin/Rscript", "/opt/R/*/bin/Rscript",
            "/Library/Frameworks/R.framework/Resources/bin/Rscript"]
    hits = sorted((h for p in pats for h in glob.glob(p)), reverse=True)
    return hits[0] if hits else None


def enabled() -> bool:
    return os.environ.get("PAPERAUDIT_RUN_CODE", "1").strip() not in ("0", "false", "no")


def scripts(folder: Path) -> list[str]:
    """Runnable scripts the folder was given with (not fetched/, not our own output folders)."""
    out = []
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder).as_posix()
        if not p.is_file() or rel.split("/")[0] in ("fetched", RUN_DIR, "reproduction"):
            continue
        if p.suffix.lower() in _RUNNABLE:
            out.append(rel)
    return out[:MAX_SCRIPTS]


def _tail(text: str, n: int = 4) -> str:
    lines = [ln.strip() for ln in (text or "").strip().splitlines() if ln.strip()]
    return " / ".join(lines[-n:])[:400]


def run_folder(folder: Path, run_python: bool = True) -> list[dict]:
    """Run the folder's scripts; write folder/ran/<name>.Rout|.out and folder/ran/RUN.json. `folder` must be a copy
    made for the review (the caller's scratch copy): the outputs are written into it."""
    folder = Path(folder)
    todo = scripts(folder)
    if not todo:
        return []
    rs = rscript()
    dest = folder / RUN_DIR
    dest.mkdir(exist_ok=True)
    if rs:  # the CRAN packages the scripts load, installed once beforehand (base and recommended ones are there)
        deps = sorted({d for rel in todo if rel.lower().endswith(".r") for d in r_dependencies(folder / rel)})
        if deps:
            install_r_packages(rs, deps)
    entries, t_start = [], time.time()
    for rel in todo:
        ext = Path(rel).suffix.lower()
        lang = _RUNNABLE[ext]
        e = {"file": rel, "lang": lang, "status": "not run", "seconds": 0.0, "detail": "", "output": ""}
        if lang == "R" and not rs:
            e["detail"] = "R is not installed on this machine: read, not run"
        elif lang == "Python" and not run_python:
            e["detail"] = "running Python scripts is switched off"
        elif time.time() - t_start > PER_PAPER:
            e["detail"] = f"not run: the {PER_PAPER} s for this paper's scripts were used up"
        else:
            e.update(_run_one(folder, rel, lang, rs))
        if e.get("_stdout"):
            name = re.sub(r"[^\w.-]+", "_", rel) + (".Rout" if lang == "R" else ".out")
            (dest / name).write_text(e.pop("_stdout"), encoding="utf-8")
            e["output"] = f"{RUN_DIR}/{name}"
        e.pop("_stdout", None)
        entries.append(e)
    # R scripts written to run one after another in one session (the first makes the objects the next uses): those
    # that stopped on "object 'x' not found" are run again together with the scripts that make what they need
    lacking = {e["file"] for e in entries if e["lang"] == "R" and _NO_OBJECT.search(e.get("_err", "") or e["detail"])}
    if rs and lacking and time.time() - t_start < PER_PAPER:
        order = _session_order(folder, [e["file"] for e in entries if e["lang"] == "R"], lacking)
        if len(order) > 1:
            got = _run_session(folder, order, rs, max(60, int(PER_PAPER - (time.time() - t_start))))
            for e in entries:
                g = got.get(e["file"])
                if g and e["file"] in lacking:
                    e.update({k: v for k, v in g.items() if k != "_stdout"})
                    e["detail"] = (g["detail"] + " (run in one R session after "
                                   + ", ".join(Path(x).name for x in order[:order.index(e["file"])]) + ")")
                    if g.get("_stdout"):
                        name = re.sub(r"[^\w.-]+", "_", e["file"]) + ".Rout"
                        (dest / name).write_text(g["_stdout"], encoding="utf-8")
                        e["output"] = f"{RUN_DIR}/{name}"
    for e in entries:
        e.pop("_err", None)
    (dest / MANIFEST).write_text(json.dumps(entries, indent=2), encoding="utf-8")
    return entries


_NO_OBJECT = re.compile(r"object '([\w.]+)' not found")
_ASSIGN = re.compile(r"^\s*([A-Za-z.][\w.]*)\s*(?:<-|=)(?!=)", re.M)


def _session_order(folder: Path, r_scripts: list[str], lacking: set[str]) -> list[str]:
    """The scripts that make the objects the lacking ones use, before them (each once, in dependency order)."""
    text = {r: (folder / r).read_text(encoding="utf-8", errors="replace") for r in r_scripts}
    makes = {r: set(_ASSIGN.findall(t)) for r, t in text.items()}
    words = {r: set(re.findall(r"[A-Za-z.][\w.]*", t)) for r, t in text.items()}
    order: list[str] = []

    def add(r: str, seen: set) -> None:
        if r in order or r in seen:
            return
        seen = seen | {r}
        for other in r_scripts:  # whoever makes an object this script uses but does not make itself
            if other != r and (words[r] - makes[r]) & makes[other] and other not in order:
                if not (words[other] - makes[other]) & makes[r] or other not in lacking:
                    add(other, seen)
        order.append(r)

    for r in sorted(lacking):
        add(r, set())
    return order


def _run_session(folder: Path, order: list[str], rs: str, budget: int) -> dict[str, dict]:
    """Source the scripts one after another in one R session; each gets its own output and status."""
    with tempfile.TemporaryDirectory(prefix="paperaudit_run_") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns(RUN_DIR))
        lines = ["local({e <- new.env(); assign('setwd', function(dir) invisible(getwd()), envir = e); "
                 "assign('install.packages', function(...) invisible(NULL), envir = e); "
                 "assign('rm', function(..., list = character(), envir = parent.frame()) if (length(list) > 3 && identical(envir, globalenv())) invisible(NULL) else base::rm(..., list = list, envir = envir), envir = e); "
                 "attach(e, name = 'paperaudit_shim')})",
                 f".libPaths(c('{r_library().as_posix()}', .libPaths()))"]
        for rel in order:
            script = work / rel
            _place_inputs(work, script)
            d = script.parent.as_posix()
            lines.append(
                f"cat('\\n##PAPERAUDIT_BEGIN {rel}\\n'); base::setwd('{d}'); "
                f"setTimeLimit(elapsed = {PER_SCRIPT}, transient = TRUE); "
                f"tryCatch(source('{script.name}', echo = FALSE, print.eval = TRUE), "
                f"error = function(e) cat('\\n##PAPERAUDIT_ERROR', conditionMessage(e), '\\n')); "
                f"setTimeLimit(elapsed = Inf); cat('\\n##PAPERAUDIT_END {rel}\\n')")
        runner = work / "_paperaudit_session.R"
        runner.write_text("\n".join(lines) + "\n", encoding="utf-8")
        try:
            r = _run_killable([rs, "--vanilla", str(runner)], work, _r_env(), budget)
            text = r.stdout or ""
        except subprocess.TimeoutExpired as ex:
            text = ex.output if isinstance(ex.output, str) else ""
        except OSError:
            return {}
    out: dict[str, dict] = {}
    for rel in order:
        m = re.search(rf"##PAPERAUDIT_BEGIN {re.escape(rel)}\n(.*?)(?:##PAPERAUDIT_END {re.escape(rel)}|\Z)",
                      text, re.S)
        if not m:
            out[rel] = {"status": "not run", "detail": "the R session stopped before this script"}
            continue
        body = m.group(1)
        err = re.search(r"##PAPERAUDIT_ERROR (.*)", body)
        body = re.sub(r"##PAPERAUDIT_ERROR .*", "", body)
        if err:
            out[rel] = {"status": "failed", "_stdout": body, "detail": f"stopped with an error: {err.group(1)[:200]}"}
        elif f"##PAPERAUDIT_END {rel}" not in text:
            out[rel] = {"status": "timed out", "_stdout": body, "detail": "the R session ran out of time in it"}
        else:
            out[rel] = {"status": "ran", "_stdout": body,
                        "detail": f"finished; printed {len(body.strip().splitlines())} lines"}
    return out


def _run_one(folder: Path, rel: str, lang: str, rs: str | None) -> dict:
    with tempfile.TemporaryDirectory(prefix="paperaudit_run_") as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns(RUN_DIR))
        script = work / rel
        _place_inputs(work, script)
        if lang == "R":
            # the authors' setwd("C:/Users/them/...") and install.packages() would stop the script on any other
            # machine: both are made harmless (on the search path, so rm(list = ls()) does not undo it)
            shim = ("local({e <- new.env(); assign('setwd', function(dir) invisible(getwd()), envir = e); "
                    "assign('install.packages', function(...) invisible(NULL), envir = e); "
                    "assign('rm', function(..., list = character(), envir = parent.frame()) if (length(list) > 3 && identical(envir, globalenv())) invisible(NULL) else base::rm(..., list = list, envir = envir), envir = e); "
                    "attach(e, name = 'paperaudit_shim')}); "
                    f".libPaths(c('{r_library().as_posix()}', .libPaths())); "
                    f"source('{script.name}', echo = FALSE, print.eval = TRUE)")
            cmd = [rs, "--vanilla", "-e", shim]
        else:
            cmd = [sys.executable, "-I", str(script)]
        env = _r_env()
        t0 = time.time()
        try:
            r = _run_killable(cmd, script.parent, env, PER_SCRIPT)
        except subprocess.TimeoutExpired as ex:
            out = ex.stdout if isinstance(ex.stdout, str) else (ex.stdout or b"").decode("utf-8", "replace")
            return {"status": "timed out", "seconds": float(PER_SCRIPT), "_stdout": out or "",
                    "detail": f"did not finish within {PER_SCRIPT} s; what it printed before is kept"}
        except OSError as ex:
            return {"status": "failed", "detail": f"could not start: {ex}"[:300]}
        secs = round(time.time() - t0, 1)
    miss = (_MISSING_R if lang == "R" else _MISSING_PY).findall(r.stderr or "")
    if r.returncode == 0:
        return {"status": "ran", "seconds": secs, "_stdout": r.stdout,
                "detail": f"finished in {secs:.0f} s" + (f"; printed {len(r.stdout.splitlines())} lines" if r.stdout else
                                                       "; printed nothing")}
    why = (f"needs the {'R package' if lang == 'R' else 'Python module'}"
           f"{'s' if len(set(miss)) > 1 else ''} {', '.join(sorted(set(miss)))}, not installed here" if miss else
           _missing_file(r.stderr) or f"stopped with an error: {_tail(r.stderr)}")
    return {"status": "failed", "seconds": secs, "_stdout": r.stdout, "detail": why, "_err": (r.stderr or "")[-3000:]}


def _run_killable(cmd: list[str], cwd: Path, env: dict, timeout: int) -> subprocess.CompletedProcess:
    """subprocess.run with a timeout that also ends every process the script started (R starts its own)."""
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    p = subprocess.Popen(cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         encoding="utf-8", errors="replace", env=env, **kw)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            import signal

            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                p.kill()
        try:
            out, err = p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            out, err = "", ""
        raise subprocess.TimeoutExpired(cmd, timeout, output=out, stderr=err)
    return subprocess.CompletedProcess(cmd, p.returncode, out, err)


def _place_inputs(work: Path, script: Path) -> None:
    """A file the script names by a path the copy does not have, found elsewhere in the folder (a data/ folder, a
    repository fetched for the paper): copied where the script looks for it."""
    have: dict[str, Path] = {}
    for p in work.rglob("*"):
        if p.is_file():
            have.setdefault(p.name.lower(), p)
    for name in script_inputs(script):
        target = (script.parent / name)
        try:
            target = target.resolve()
            if not str(target).startswith(str(work.resolve())) or target.exists():
                continue
        except OSError:
            continue
        src = have.get(Path(name).name.lower())
        if src is not None and src.resolve() != target:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


def _missing_file(err: str) -> str:
    m = re.search(r"cannot open (?:file|compressed file) '([^']+)'|No such file or directory: '([^']+)'|"
                  r"FileNotFoundError: .*?'([^']+)'|cannot open the connection.*?\n.*?'([^']+)'", err or "", re.S)
    if not m:
        return ""
    name = next(g for g in m.groups() if g)
    return f"stopped: it reads {Path(name).name}, which the folder does not contain"


def load_manifest(folder: Path) -> dict[str, dict]:
    p = Path(folder) / RUN_DIR / MANIFEST
    try:
        return {e["file"]: e for e in json.loads(p.read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError):
        return {}
