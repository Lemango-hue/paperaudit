"""paperaudit app: the same reviewer as review.py, in the browser, for people who do not use a terminal.

    python app.py          (or double-click start.bat on Windows, start.command on macOS)

A small local server (Python standard library only, bound to 127.0.0.1) serves one page: drop paper folders or PDFs,
optionally paste an Anthropic API key, and press Review. It runs `review.py` unchanged in a subprocess and shows the
dossiers when it is done. The key lives only in this process's memory and in the environment of that subprocess; it
is never written to disk. Uploaded papers and results go to app_runs/<run>/ next to this file.
"""
from __future__ import annotations

import io
import json
from concurrent.futures import ThreadPoolExecutor
import mimetypes
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
import zipfile
from html import unescape as html_unescape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("PAPERAUDIT_RUNS") or ROOT / "app_runs")
UI = ROOT / "app" / "index.html"
TOKEN = secrets.token_urlsafe(24)  # every API call must carry it: other web pages cannot drive this server
STATE: dict = {"key": os.environ.get("ANTHROPIC_API_KEY", ""), "key_from_env": bool(os.environ.get("ANTHROPIC_API_KEY"))}
RUN_LOCK = threading.Lock()
LINE = re.compile(r"^\s+(?P<pid>[^:]+): (?P<n>\d+) claims \{(?P<v>[^}]*)\} -> (?P<dec>.+?) \[(?P<s>\d+)s, (?P<by>[^\]]+)\]")


def _safe_rel(p: str) -> Path | None:
    parts = [x for x in re.split(r"[\\/]+", p) if x not in ("", ".")]
    if not parts or any(x == ".." or ":" in x for x in parts):
        return None
    return Path(*parts)


INTERNAL = [(re.compile(r"\s*[—-]?\s*\(?(?:see )?reproduction/\S+?\.py\)?"), ""),
            (re.compile(r"\s*\((?:claim|claims) [\d, and]+: CONTRADICTED\)\.?"), "."),
            (re.compile(r"\s*\[[^\]]*·[^\]]*\]"), ""), (re.compile(r"\bsentence p\d+\.s\d+\b"), "")]
HOLDS = re.compile(r"difference holds|understates its significance|does not overturn|conclusion (?:still )?holds|"
                   r"result (?:still )?holds|finding (?:still )?holds", re.I)
DATA_EXT = {".csv", ".tsv", ".xlsx", ".xls", ".json", ".txt", ".rda", ".rds", ".h5", ".dta", ".sav", ".mat"}
CODE_EXT = {".r", ".py", ".m", ".do", ".ipynb", ".sh", ".jl", ".sas"}


OCR_WORDS = [("aUlele", "allele"), ("alele", "allele"), ("Azheimer", "Alzheimer"), ("highiy", "highly"),
             ("assocition", "association"), ("diwase", "disease"), ("ofApoE", "of ApoE"), ("andj", "and")]


def clean(s: str) -> str:
    """Text for readers: no internal file paths, citation tags or sentence ids."""
    s = str(s or "")
    for rx, rep in INTERNAL:
        s = rx.sub(rep, s)
    s = s.replace("andj'A4", "and βA4")
    s = re.sub(r",B(?=[A-Z0-9-])", "β", s)  # ',BA4' / ',B-amyloid': a scanned Greek beta
    s = re.sub(r"(?<![\w])(?:fl|f|3|\.3|j'|\()A4\b", "βA4", s)  # other ways a scan reads βA4
    s = re.sub(r"(\d) t (\d)", r"\1 ± \2", s)  # a scanned ±
    for bad, good in OCR_WORDS:
        s = re.sub(rf"\b{bad}\b", good, s)
    s = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", s)).replace("..", ".").replace(";.", ".")
    return s.strip()


def reader_view(d: dict) -> dict:
    """What a reader needs first: the problems found (and whether they change the conclusion), how much could be
    checked, the paper's main claims and the expert's main points. Built only from the dossier; nothing is added."""
    claims = d.get("claims") or []
    docs = (d.get("reporting_gaps") or {}).get("documented_problems") or []
    problems, used = [], set()
    for c in claims:
        if c.get("status") != "CONTRADICTED":
            continue
        txt = next((x["text"] for x in docs if re.search(rf"\bclaims? [\d, and]*\b{c.get('n')}\b", x.get("text", ""))),
                   c.get("status_detail") or c.get("rationale", ""))
        used.add(txt)
        problems.append({"n": c.get("n"), "text": clean(txt), "impact": "holds" if HOLDS.search(txt) else "unclear",
                         "cite": (c.get("stated_at") or [""])[0]})
    for x in docs:
        if x.get("text") not in used:
            problems.append({"n": None, "text": clean(x.get("text", "")),
                             "impact": "holds" if HOLDS.search(x.get("text", "")) else "unclear", "cite": x.get("cite", "")})
    for p in problems:  # an overstated word or a mistyped table cell is not a wrong result
        if p["text"].startswith("Wording:") or re.search(r"% of the column's", p["text"]):
            p["impact"] = "holds"
        m = re.search(r"([\d,]+) is [\d.]+% of the column's ([\d,]+), not ([\d.]+)%", p["text"])
        if m:  # a count far too small for its percentage: the scan probably cut the cell's first digits
            n, col, pct = (float(x.replace(",", "")) for x in m.groups())
            if n and pct * col / 100 > 10 * n:
                p["scan"] = True
        if p["text"].startswith("A published correction"):  # the authors' own fix: say it short
            p["impact"] = "holds"
            p["text"] = re.split(r"(?<=[.:])\s", p["text"], 1)[0].rstrip(":") + "."
    counts = d.get("status_counts") or {}
    total = sum(counts.values()) or len(claims) or 1
    checked = counts.get("VERIFIED", 0) + counts.get("CONTRADICTED", 0)
    decision = (d.get("recommendation") or {}).get("decision", "")
    if decision == "Reject":
        verdict = "reject"
    elif any(p["impact"] == "unclear" for p in problems):
        verdict = "doubt"  # a result may be wrong
    elif decision == "Major revision":
        verdict = "design"  # the numbers hold; how the study was done is the problem
    elif problems:
        verdict = "minor"
    else:
        verdict = "ok"
    main = [c for c in claims if any("· abstract ·" in s for s in c.get("stated_at") or [])]
    main_na = [c.get("n") for c in main if c.get("status") == "CANNOT BE ASSESSED"]
    if verdict in ("ok", "minor") and checked < total / 2:
        verdict = "little"
    main = [c.get("n") for c in main]
    ex = d.get("expert") or {}
    nums = [set(re.findall(r"\d+\.\d+", x["text"])) for x in problems]
    points = [{"text": clean(m.get("text", "")), "cite": m.get("cite", "")} for m in (ex.get("major") or [])
              if not any(len(n & set(re.findall(r"\d+\.\d+", m.get("text", "")))) >= 2 for n in nums)][:3]
    concl = ex.get("conclusion") or {}
    conclusion = {"text": clean(concl.get("text", "")), "cite": concl.get("cite", "")} if concl.get("text") else None
    if any(p["impact"] == "unclear" for p in problems):
        numbers = "doubt"
    elif problems:
        numbers = "minor"
    else:
        numbers = "ok" if checked >= total / 2 else "little"
    ai = "anthropic" in str(d.get("judged_by", ""))
    design = ("bad" if decision == "Reject" else "doubts" if decision == "Major revision" else "ok") if ai else "none"
    return {"verdict": verdict, "numbers": numbers, "design": design, "main_na": main_na, "problems": problems, "checked": checked, "total": total, "main": main,
            "points": points, "conclusion": conclusion}


class Run:
    def __init__(self) -> None:
        self.id = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
        self.dir = RUNS / self.id
        self.collection = self.dir / "collection"
        self.out = self.dir / "out"
        self.collection.mkdir(parents=True)
        self.proc: subprocess.Popen | None = None
        self.lines: list[str] = []
        self.papers: dict[str, dict] = {}
        self.order: list[str] = []
        self.started = self.ended = 0.0
        self.engine = "rules"
        self.state = "uploading"  # uploading -> running -> done | failed | stopped

    @classmethod
    def load(cls, run_dir: Path) -> "Run | None":
        """A finished run from an earlier session of the app, read back from disk."""
        out = run_dir / "out"
        if not (out / "run_details.json").exists():
            return None
        r = cls.__new__(cls)
        r.id, r.dir, r.collection, r.out = run_dir.name, run_dir, run_dir / "collection", out
        r.proc, r.lines = None, []
        r.order = sorted(p.parent.name for p in out.glob("*/dossier.json"))
        r.papers = {p: {"id": p, "stage": "done"} for p in r.order}
        details = json.loads((out / "run_details.json").read_text(encoding="utf-8"))
        r.engine = "rules" if details.get("backend") == "rules" else "claude"
        r.started, r.ended = 0.0, float(details.get("total_seconds") or 0)
        r.state = "done"
        return r

    def tidy(self) -> None:
        """A single bare PDF becomes a paper folder of its own (review.py would read the upload folder as the paper)."""
        top = [p for p in self.collection.iterdir()]
        if len(top) == 1 and top[0].is_file() and top[0].suffix.lower() == ".pdf":
            d = self.collection / re.sub(r"[^\w.-]+", "_", top[0].stem)[:80]
            d.mkdir()
            top[0].rename(d / top[0].name)

    def discover(self) -> list[str]:
        sys.path.insert(0, str(ROOT))
        try:
            import review  # noqa: PLC0415  the reviewer's own rule for what is a paper
            _, folders = review.paper_folders(self.collection)
            return [f.name for f in folders]
        except Exception:
            return []

    def start(self, key: str, lang: str = "en") -> None:
        self.lang = lang
        self.tidy()
        self.order = self.discover()
        self.papers = {p: {"id": p, "stage": "waiting"} for p in self.order}
        self.engine = "claude" if key else "rules"
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
        env.pop("ANTHROPIC_API_KEY", None)
        if key:
            env["ANTHROPIC_API_KEY"] = key
        cmd = [sys.executable, str(ROOT / "review.py"), str(self.collection), "--out", str(self.out),
               "--llm", "anthropic" if key else "none"]
        self.started = time.time()
        self.state = "running"
        self.proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, encoding="utf-8", errors="replace", bufsize=1)
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self) -> None:
        assert self.proc and self.proc.stdout
        for raw in self.proc.stdout:
            line = raw.rstrip("\n")
            self.lines.append(line)
            m = LINE.match(line)
            if m and m["pid"] in self.papers:
                final = self.engine == "rules" or m["by"].strip() != "rules"
                self.papers[m["pid"]].update(stage="done" if final else "draft", decision=m["dec"].strip())
        code = self.proc.wait()
        if code == 0 and self.state != "stopped" and STATE["key"]:  # plain words ready before anyone opens a report
            for pid in self.order:
                rep = self.report(pid)
                if not rep.get("error"):
                    rep["run"] = self.id
                    first = getattr(self, "lang", "en")
                    threading.Thread(target=lambda r=rep, a=first: (_safe_plain(r, a), _safe_plain(r, "es" if a == "en" else "en")),
                                     daemon=True).start()
        self.ended = time.time()
        if self.state != "stopped":
            self.state = "done" if code == 0 else "failed"

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.state = "stopped"
            self.proc.terminate()

    def phase(self) -> str:
        if self.state != "running":
            return ""
        stages = [p["stage"] for p in self.papers.values()]
        if not any(s != "waiting" for s in stages):
            return "Reading the papers and fetching the data they cite"
        if self.engine == "claude" and any(s == "draft" for s in stages):
            return "Claude is checking each claim"
        return "Checking each claim"

    def results(self) -> dict:
        res = {"papers": [], "summary": None, "run": self.id, "engine": self.engine,
               "when": f"{self.id[:4]}-{self.id[4:6]}-{self.id[6:8]} {self.id[9:11]}:{self.id[11:13]}"}
        for pid in self.order:
            f = self.out / pid / "dossier.json"
            if not f.exists():
                res["papers"].append({"id": pid, "missing": True})
                continue
            d = json.loads(f.read_text(encoding="utf-8"))
            rec = d.get("recommendation") or {}
            cc = d.get("citation_check") or {}
            finds = [k.get("text", "") if isinstance(k, dict) else str(k) for k in d.get("key_findings") or []]
            res["papers"].append({
                "id": pid, "title": clean(d.get("title") or pid), "decision": rec.get("decision", ""),
                "confidence": rec.get("confidence", ""), "reason": rec.get("reason", ""),
                "counts": d.get("status_counts") or {}, "cited": cc.get("checked", 0), "confirmed": cc.get("confirmed", 0),
                "finding": finds[0] if finds else "", "judged_by": d.get("judged_by", ""), "reader": reader_view(d),
                "dossier": f"/runs/{self.id}/out/{pid}/dossier.html"})
        rd = self.out / "run_details.json"
        if rd.exists():
            r = json.loads(rd.read_text(encoding="utf-8"))
            res["summary"] = {"seconds": r.get("total_seconds"), "cost": r.get("estimated_cost_usd"),
                              "citations": r.get("citations"), "note": r.get("backend_note", ""),
                              "html": f"/runs/{self.id}/out/collection_summary.html"
                              if (self.out / "collection_summary.html").exists() else ""}
        return res

    def report(self, pid: str) -> dict:
        """One paper in plain terms: every claim in one of three buckets, with its reason and its evidence."""
        base = self.out / pid
        f = base / "dossier.json"
        if pid not in self.order or not f.exists():
            return {"error": "not found"}
        d = json.loads(f.read_text(encoding="utf-8"))
        url = f"/runs/{self.id}/out/{pid}/"
        ev: dict = {}
        h = base / "dossier.html"
        if h.exists():  # the dossier's own evidence: page images with the cited words' boxes, or a table/code excerpt
            t = h.read_text(encoding="utf-8")
            m = re.search(r"<script[^>]*id=.?evdata.?[^>]*>(.*?)</script>", t, re.S)
            data = json.loads(m[1]) if m else []
            for i, txt in re.findall(r"<a class=.?cite.?[^>]*data-ev=.?(\d+).?[^>]*>(.*?)</a>", t):
                cite = html_unescape(re.sub(r"<[^>]+>", "", txt)).strip()
                if int(i) < len(data) and cite not in ev:
                    e = dict(data[int(i)])
                    if e.get("img"):
                        e["img"] = url + e["img"]
                    ev[cite] = e
        problems = (d.get("reporting_gaps") or {}).get("documented_problems") or []

        def why(c: dict) -> str:
            st = c.get("status", "")
            if st == "CONTRADICTED":
                for p in problems:
                    if re.search(rf"\bclaim {c.get('n')}\b", p.get("text", "")):
                        return re.sub(r"\s*\(claim \d+: CONTRADICTED\)\.?$", "", p["text"])
                return c.get("status_detail") or c.get("rationale", "")
            if st == "CANNOT BE ASSESSED":
                return c.get("why_not_assessed") or c.get("status_detail") or c.get("rationale", "")
            return c.get("rationale", "")

        def where(c: dict) -> str:
            return next((x for x in c.get("stated_at") or [] if x in ev), "")

        def support(c: dict) -> str:  # the rules alone match words, not meaning: no "what backs it" without AI
            if c.get("status") != "VERIFIED" or "anthropic" not in str(d.get("judged_by", "")):
                return ""
            own = set(c.get("stated_at") or [])
            return next((e["cite"] for e in c.get("evidence") or [] if e.get("role") == "supports" and e.get("cite") in ev
                         and e["cite"] not in own), "")

        claims = [{"n": c.get("n"), "text": clean(c.get("claim", "")), "status": c.get("status", ""), "why": clean(why(c)),
                   "caveat": clean((c.get("issues") or [""])[0]) if c.get("status") == "VERIFIED" else "",
                   "cite": where(c), "support": support(c)} for c in d.get("claims") or []]
        used = sum(1 for c in d.get("claims") or [] if re.search(r"\.(csv|tsv|xlsx?|json|txt|rda|rds|dta|sav)\b",
                                                                 json.dumps([c.get("evidence"), c.get("data")]), re.I))
        rec, cc = d.get("recommendation") or {}, d.get("citation_check") or {}
        rv = reader_view(d)
        for e in ev.values():  # the quote as it reads on the page, not as the scan read it
            if isinstance(e, dict) and e.get("text"):
                e["text"] = clean(e["text"])
        for x in rv["problems"] + rv["points"] + ([rv["conclusion"]] if rv["conclusion"] else []):
            x["cite"] = x["cite"] if x["cite"] in ev else ""
        return {"id": pid, "title": clean(d.get("title") or pid), "summary": clean(d.get("summary", "")),
                "decision": rec.get("decision", ""), "confidence": rec.get("confidence", ""),
                "counts": d.get("status_counts") or {}, "cited": cc.get("checked", 0), "confirmed": cc.get("confirmed", 0),
                "claims": claims, "reader": rv, "inputs": {**self.inputs(pid), "data_used": used}, "run": self.id,
                "questions": [clean(q if isinstance(q, str) else q.get("text", "")) for q in d.get("questions_for_authors") or []],
                "evidence": ev, "dossier": url + "dossier.html", "judged_by": d.get("judged_by", "")}

    def inputs(self, pid: str) -> dict:
        """What the review had to work with: the paper, data files, code (so two checks of one paper can differ)."""
        folder = next((p for p in self.collection.rglob("*") if p.is_dir() and p.name == pid), None)
        files = [f for f in folder.rglob("*") if f.is_file()] if folder else []
        ext = [f.suffix.lower() for f in files]
        return {"pdf": sum(e == ".pdf" for e in ext), "data": sum(e in DATA_EXT for e in ext),
                "code": sum(e in CODE_EXT for e in ext)}

    def status(self) -> dict:
        end = self.ended or time.time()
        out = {"run": self.id, "state": self.state, "engine": self.engine, "phase": self.phase(),
               "elapsed": round(end - self.started, 1) if self.started else 0,
               "papers": [self.papers[p] for p in self.order], "tail": self.lines[-4:]}
        if self.state in ("done", "stopped", "failed"):
            out["results"] = self.results()
            if self.state == "failed":
                out["tail"] = self.lines[-12:]
        return out


RUN: Run | None = None
LOADED: dict = {}
PLAIN_CACHE: dict = {}


def get_run(run_id: str) -> "Run | None":
    if RUN and RUN.id == run_id:
        return RUN
    if run_id not in LOADED and re.fullmatch(r"[\w-]+", run_id or "") and (RUNS / run_id).is_dir():
        LOADED[run_id] = Run.load(RUNS / run_id)
    return LOADED.get(run_id)


def history() -> list:
    out = []
    for d in sorted((p for p in RUNS.iterdir() if p.is_dir()), reverse=True):
        r = get_run(d.name) if not (RUN and RUN.id == d.name and RUN.state == "running") else None
        if r and r.state == "done":
            out.append(r.results())
    return out[:20]
PLAIN_LOCK = threading.Lock()
PLAIN_RULES = (
    "Field rules: 'title_fixed' is the paper's title in its ORIGINAL language: only repair obvious scanning errors "
    "(for example ',B' for the Greek beta), never translate or reword it. Each claim 'why' must be one or two plain "
    "sentences with NO formula; if the original why has a calculation, put that calculation alone in a new field "
    "'math' (copy it, do not change it). Each 'points' item: ONE sentence of at most 25 words, no jargon. 'caveat' and every 'points', 'problems' and 'questions' item: plain and "
    "short, with no formula; in 'questions' replace 'Claim 6' by '#6'. Each claim 'text': what the paper claims, "
    "in at most 25 plain words, keeping every number it gives (statistics included). 'one_line': ONE sentence of at most 25 words "
    "saying what the study found, for anyone. In 'problems' and in a contradicted claim's 'why', first say in everyday "
    "words what the mistake means for the reader (for example: a key figure does not match a simple recalculation from the "
    "paper's own numbers; if the recalculation is right, the result is even stronger), then the numbers. Only for a "
    "recalculated test statistic, add that the authors may have used another method. In 'problems' and in 'one_line' "
    "never use statistical symbols (Z, P, SE, CI): say what the numbers mean in words; the numbers stay in 'math'. "
    "Never mention reviewers, 'the expert' or 'the first reviewer'. Never write sentence codes like 'p3.s1'. Never say the paper has no figure: say the figures were not examined. General rules: write "
    "for a reader with no science background. Short sentences, no jargon (explain a term in a few words if it must "
    "stay), at most two sentences per field. Start each 'why' with what it means in everyday words (for example: the "
    "paper's own numbers give 5.07, not the 2.44 it reports). Leave out "
    "bracketed source references, and never write phrases like 'in plain words', 'simply put', 'this means' or 'what it means' (in any language). Keep every number, name and unit exactly as written. Do not add facts, opinions or "
    "advice that are not in the original, and do not soften or strengthen any finding. Keep the same JSON shape, the "
    "same keys and the same 'n' values. Reply with the JSON only.")


def _rewrite_safe(client, part: dict, language: str, translate: bool = False) -> dict:
    try:
        return _rewrite(client, part, language, translate)
    except Exception:
        return {}


def _rewrite(client, part: dict, language: str, translate: bool = False) -> dict:
    if translate:
        prompt = (f"Translate every text value in this JSON into plain, natural {language} for a reader with no science "
                  "background. Say exactly the same thing: add nothing, drop nothing, keep every number, name and unit. "
                  "Keep the same JSON shape, keys and 'n' values; do not translate 'math'. "
                  "Reply with the JSON only.\n\n" + json.dumps(part, ensure_ascii=False))
    else:
        prompt = (f"Rewrite every text value in this JSON in plain {language}; every field except 'title_fixed' MUST be "
                  f"written in {language}, even if the original is in another language. {PLAIN_RULES}\n\n"
                  + json.dumps(part, ensure_ascii=False))
    for attempt in range(2):
        try:
            msg = client.messages.create(model="claude-haiku-5-5", max_tokens=6000,
                                         messages=[{"role": "user", "content": prompt}])
            text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
            return json.loads(text[text.find("{"): text.rfind("}") + 1])
        except Exception:
            if attempt:
                raise
    return {}


def _safe_plain(rep: dict, lang: str) -> None:
    try:
        plain(rep, lang)
    except Exception:
        pass


def plain(rep: dict, lang: str) -> dict:
    """The report's words rewritten for someone with no science background, by Claude Haiku, in a few small requests
    sent at once. Numbers are kept as they are and nothing is added; the technical dossier keeps the original wording.
    Cached per run, paper and language (two calls for the same report wait for one answer)."""
    key = (rep.get("run"), rep["id"], lang)
    with PLAIN_LOCK:
        slot = PLAIN_CACHE.setdefault(key, {"done": threading.Event(), "value": None, "error": None, "owner": None})
        mine = slot["owner"] is None
        if mine:
            slot["owner"] = threading.get_ident()
    disk = RUNS / str(rep.get("run")) / f"plain_{rep['id']}_{lang}.json"
    if mine and disk.exists():  # kept from an earlier session
        try:
            slot["value"] = json.loads(disk.read_text(encoding="utf-8"))
            slot["done"].set()
            return slot["value"]
        except Exception:
            pass
    if not mine:
        slot["done"].wait(240)
        if slot["error"]:
            raise RuntimeError(slot["error"])
        return slot["value"]
    try:
        import anthropic  # noqa: PLC0415

        client = anthropic.Anthropic(api_key=STATE["key"])
        if lang == "es":  # translated from the English plain text, so both languages say the same
            base = plain(rep, "en")
            parts = [{k: base[k] for k in ("one_line", "summary", "conclusion") if k in base},
                     {k: base[k] for k in ("points", "problems") if k in base}, {"questions": base.get("questions", [])}]
            cl = base.get("claims", [])
            parts += [{"claims": cl[k:k + 4]} for k in range(0, len(cl), 4)]
            with ThreadPoolExecutor(max_workers=10) as ex:
                done = list(ex.map(lambda part: _rewrite_safe(client, part, "Spanish", translate=True), parts))
            out = dict(base)
            for d_ in done[:3]:
                out.update(d_)
            tr = {c.get("n"): c for d_ in done[3:] for c in d_.get("claims", [])}
            out["claims"] = [{**c, **tr.get(c.get("n"), {})} for c in cl]
            slot["value"] = out
            if all(done):
                try:
                    disk.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
                except OSError:
                    pass
            return out
        language = "English"
        rv = rep["reader"]
        claims = [{"n": c["n"], "text": c["text"], "why": c["why"], "caveat": c.get("caveat", "")} for c in rep["claims"]]
        head = {"title_fixed": rep["title"], "summary": rep["summary"], "one_line": rep["summary"],
                "conclusion": (rv["conclusion"] or {}).get("text", ""),
                "points": [x["text"] for x in rv["points"]], "problems": [x["text"] for x in rv["problems"]],
                "questions": rep["questions"]}
        heads = [{k: head[k] for k in ("title_fixed", "one_line", "summary", "conclusion")}, {k: head[k] for k in ("points", "problems")},
                 {"questions": head["questions"]}]
        parts = heads + [{"claims": claims[k:k + 3]} for k in range(0, len(claims), 3)]
        with ThreadPoolExecutor(max_workers=10) as ex:
            done = list(ex.map(lambda part: _rewrite_safe(client, part, language), parts))
        out = {}
        for d in done[:3]:
            out.update(d)
        out["claims"] = [c for d in done[3:] for c in d.get("claims", [])]
        slot["value"] = out
        if all(done):
            try:
                disk.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
        return out
    except Exception as e:
        slot["error"] = type(e).__name__
        with PLAIN_LOCK:
            PLAIN_CACHE.pop(key, None)  # a later click may try again
        raise
    finally:
        slot["done"].set()


class Handler(BaseHTTPRequestHandler):
    server_version = "paperaudit"

    def log_message(self, *a) -> None:  # quiet console
        pass

    def _send(self, code: int, body: bytes, ctype: str = "application/json", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj).encode())

    def _authed(self) -> bool:
        if self.headers.get("X-Token") == TOKEN:
            return True
        self._json({"error": "forbidden"}, 403)
        return False

    def _body(self) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            html = UI.read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
            return self._send(200, html.encode(), "text/html; charset=utf-8")
        if u.path == "/api/state":
            if not self._authed():
                return
            return self._json({"has_key": bool(STATE["key"]), "key_from_env": STATE["key_from_env"],
                               "run": RUN.status() if RUN and RUN.state != "uploading" else None})
        if u.path == "/api/status":
            if not self._authed():
                return
            return self._json(RUN.status() if RUN else {"state": "idle"})
        if u.path == "/api/report":
            if not self._authed():
                return
            q = parse_qs(u.query)
            r = get_run(q.get("run", [""])[0])
            if not r:
                return self._json({"error": "not found"}, 404)
            return self._json(r.report(q.get("paper", [""])[0]))
        if u.path == "/api/history":
            if not self._authed():
                return
            return self._json({"runs": history()})
        if u.path == "/api/plain":
            if not self._authed():
                return
            q = parse_qs(u.query)
            r = get_run(q.get("run", [""])[0])
            if not r or not STATE["key"]:
                return self._json({"error": "unavailable"}, 404)
            rep = r.report(q.get("paper", [""])[0])
            if rep.get("error"):
                return self._json(rep, 404)
            rep["run"] = r.id
            try:
                return self._json(plain(rep, "es" if q.get("lang", ["en"])[0] == "es" else "en"))
            except Exception as e:  # the plain words are a convenience: the report stands without them
                return self._json({"error": type(e).__name__}, 502)
        m = re.match(r"^/runs/([\w-]+)/download$", u.path)
        if m:
            d = RUNS / m[1] / "out"
            if not d.is_dir():
                return self._send(404, b"not found", "text/plain")
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                for f in d.rglob("*"):
                    if f.is_file():
                        z.write(f, f.relative_to(d))
            return self._send(200, buf.getvalue(), "application/zip",
                              {"Content-Disposition": f'attachment; filename="paperaudit_{m[1]}.zip"'})
        m = re.match(r"^/runs/([\w-]+)/out/(.+)$", u.path)
        if m:
            rel = _safe_rel(unquote(m[2]))
            f = (RUNS / m[1] / "out" / rel) if rel else None
            if not f or not f.is_file():
                return self._send(404, b"not found", "text/plain")
            ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or f.suffix in (".py", ".R", ".r", ".md", ".json", ".csv", ".log"):
                ctype = ("text/html" if f.suffix == ".html" else "text/plain") + "; charset=utf-8"
            return self._send(200, f.read_bytes(), ctype)
        self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:  # noqa: N802
        global RUN
        u = urlparse(self.path)
        if not self._authed():
            return
        if u.path == "/api/key":
            STATE["key"] = json.loads(self._body() or b"{}").get("key", "").strip()
            STATE["key_from_env"] = False
            return self._json({"has_key": bool(STATE["key"])})
        if u.path == "/api/quote":
            text = json.loads(self._body() or b"{}").get("text", "")[:2000]
            if not STATE["key"] or not text:
                return self._json({"text": text})
            try:
                import anthropic  # noqa: PLC0415
                msg = anthropic.Anthropic(api_key=STATE["key"]).messages.create(
                    model="claude-haiku-5-5", max_tokens=800, messages=[{"role": "user", "content":
                        "This sentence was read from a scanned scientific paper and has scanning errors. Fix ONLY the "
                        "scanning errors (wrong letters, '±' read as 't', Greek letters, broken words). Do not change, "
                        "translate or reword anything else. Reply with the corrected sentence only.\n\n" + text}])
                return self._json({"text": "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()})
            except Exception:
                return self._json({"text": text})
        if u.path == "/api/new":
            with RUN_LOCK:
                if RUN and RUN.state == "running":
                    return self._json({"error": "a review is running"}, 409)
                RUN = Run()
            return self._json({"run": RUN.id})
        if u.path == "/api/upload":
            q = parse_qs(u.query)
            rel = _safe_rel(q.get("path", [""])[0])
            if not RUN or RUN.state != "uploading" or q.get("run", [""])[0] != RUN.id or rel is None:
                return self._json({"error": "bad upload"}, 400)
            dst = RUN.collection / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(self._body())
            return self._json({"ok": True})
        if u.path == "/api/papers":  # what review.py will treat as papers, before starting
            if not RUN:
                return self._json({"papers": []})
            RUN.tidy()
            return self._json({"papers": RUN.discover()})
        if u.path == "/api/start":
            with RUN_LOCK:
                if not RUN or RUN.state != "uploading":
                    return self._json({"error": "nothing to review"}, 400)
                body = json.loads(self._body() or b"{}")
                RUN.start(STATE["key"] if body.get("ai", True) else "", "es" if body.get("lang") == "es" else "en")
            return self._json(RUN.status())
        if u.path == "/api/stop":
            if RUN:
                RUN.stop()
            return self._json({"ok": True})
        self._json({"error": "not found"}, 404)


def free_port(start: int = 8770) -> int:
    for p in range(start, start + 40):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                continue
    raise SystemExit("no free port between 8770 and 8809")


def main() -> None:
    global RUN
    RUNS.mkdir(exist_ok=True)
    for d in sorted((p for p in RUNS.iterdir() if p.is_dir()), reverse=True):  # show the last finished review again
        RUN = Run.load(d)
        if RUN:
            break
    port = int(os.environ.get("PAPERAUDIT_PORT") or 0) or free_port()
    ThreadingHTTPServer.request_queue_size = 128
    ThreadingHTTPServer.daemon_threads = True
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"paperaudit is open at {url}  (close this window to quit)", flush=True)
    if "--no-browser" not in sys.argv and not os.environ.get("PAPERAUDIT_NO_BROWSER"):
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
