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
RUNS = ROOT / "app_runs"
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

    def start(self, key: str) -> None:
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
        res = {"papers": [], "summary": None}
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
                "id": pid, "title": d.get("title") or pid, "decision": rec.get("decision", ""),
                "confidence": rec.get("confidence", ""), "reason": rec.get("reason", ""),
                "counts": d.get("status_counts") or {}, "cited": cc.get("checked", 0), "confirmed": cc.get("confirmed", 0),
                "finding": finds[0] if finds else "", "judged_by": d.get("judged_by", ""),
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
            cites = list(c.get("stated_at") or [])
            if c.get("status") == "VERIFIED":
                cites = [e["cite"] for e in c.get("evidence") or [] if e.get("role") == "supports"] + cites
            return next((x for x in cites if x in ev), cites[0] if cites else "")

        claims = [{"n": c.get("n"), "text": c.get("claim", ""), "status": c.get("status", ""), "why": why(c),
                   "cite": where(c)} for c in d.get("claims") or []]
        rec, cc = d.get("recommendation") or {}, d.get("citation_check") or {}
        return {"id": pid, "title": d.get("title") or pid, "summary": d.get("summary", ""),
                "decision": rec.get("decision", ""), "confidence": rec.get("confidence", ""),
                "counts": d.get("status_counts") or {}, "cited": cc.get("checked", 0), "confirmed": cc.get("confirmed", 0),
                "claims": claims, "problems": problems, "questions": d.get("questions_for_authors") or [],
                "evidence": ev, "dossier": url + "dossier.html", "judged_by": d.get("judged_by", "")}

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
PLAIN_CACHE: dict = {}
PLAIN_LOCK = threading.Lock()
PLAIN_RULES = (
    "for a reader with no science background. Short sentences, no jargon (explain a term in a few words if it must "
    "stay), at most two sentences per field. Start each 'why' with what it means in everyday words (for example: the "
    "paper's own numbers give 5.07, not the 2.44 it reports); a formula, if kept, goes after that sentence. Leave out "
    "bracketed source references, and never write phrases like 'in plain words' or 'simply put'. Keep every number, name and unit exactly as written. Do not add facts, opinions or "
    "advice that are not in the original, and do not soften or strengthen any finding. Keep the same JSON shape, the "
    "same keys and the same 'n' values. Reply with the JSON only.")


def _rewrite(client, part: dict, language: str) -> dict:
    prompt = f"Rewrite every text value in this JSON in plain {language} {PLAIN_RULES}\n\n" + json.dumps(part, ensure_ascii=False)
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
    if not mine:
        slot["done"].wait(240)
        if slot["error"]:
            raise RuntimeError(slot["error"])
        return slot["value"]
    try:
        import anthropic  # noqa: PLC0415
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

        client = anthropic.Anthropic(api_key=STATE["key"])
        language = "Spanish" if lang == "es" else "English"
        claims = [{"n": c["n"], "text": c["text"], "why": c["why"]} for c in rep["claims"]]
        parts = [{"title": rep["title"], "summary": rep["summary"],
                  "problems": [p.get("text", "") for p in rep["problems"]],
                  "questions": [q if isinstance(q, str) else q.get("text", "") for q in rep["questions"]]}]
        parts += [{"claims": claims[k:k + 4]} for k in range(0, len(claims), 4)]
        with ThreadPoolExecutor(max_workers=6) as ex:
            done = list(ex.map(lambda part: _rewrite(client, part, language), parts))
        out = {**done[0], "claims": [c for d in done[1:] for c in d.get("claims", [])]}
        slot["value"] = out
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
            if not RUN or q.get("run", [""])[0] != RUN.id:
                return self._json({"error": "not found"}, 404)
            return self._json(RUN.report(q.get("paper", [""])[0]))
        if u.path == "/api/plain":
            if not self._authed():
                return
            q = parse_qs(u.query)
            if not RUN or q.get("run", [""])[0] != RUN.id or not STATE["key"]:
                return self._json({"error": "unavailable"}, 404)
            rep = RUN.report(q.get("paper", [""])[0])
            if rep.get("error"):
                return self._json(rep, 404)
            rep["run"] = RUN.id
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
                RUN.start(STATE["key"])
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
    port = free_port()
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
