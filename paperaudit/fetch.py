"""Fetch the public data, code and supplements a paper itself cites, when its folder does not hold them.

The competition rules allow (5(a)(ii)) "public datasets, code, or records that the paper itself cites (for example, a
dataset accession number listed in the paper), when needed to redo its analysis", and forbid (5(b)) searching for other
people's assessments of the paper. So this module:

- reads only what the paper (and its folder's README) names: repository DOIs and links (Zenodo, Figshare, Dryad, OSF,
  Harvard Dataverse, GitHub), GEO series accessions and the paper's own supplementary-file DOIs;
- never searches the web, and never opens a reference-list entry (other works the paper cites), a review, a comment
  or a correction;
- fetches data only when the folder has no data tables of its own, and code only when it has no code;
- keeps only small readable files (tables, text, code), within a size and time budget;
- writes everything to fetched/<source>/ in a scratch copy of the paper folder, with fetched/SOURCES.md saying where
  each file came from and which sentence of the paper cites it. Fetched code is read, never run.

Set PAPERAUDIT_FETCH=0 (or pass --no-fetch to review.py) to turn it off.
"""
from __future__ import annotations

import gzip
import io
import json
import os
import re
import shutil
import tempfile
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from .data import CODE_EXT, DATA_EXT

MAX_FILE = 40 * 1024 * 1024      # bytes per file
MAX_ZIP = 80 * 1024 * 1024       # bytes per archive: only its tables, text and code are kept (each under MAX_FILE)
MAX_TOTAL = 80 * 1024 * 1024     # bytes per paper
MAX_FILES = 40                   # files per paper
MAX_SOURCES = 5                  # repositories per paper
TIME_BUDGET = 150                # seconds per paper
TIMEOUT = 20                     # seconds per request
UA = {"User-Agent": "paperaudit/1.0 (scientific paper review; fetches only resources the paper cites)"}

KEEP = DATA_EXT | CODE_EXT | {".json", ".tab", ".dat", ".md", ".rst", ".pdf"}  # .pdf: supplementary documents
SKIP_DIRS = {".git", ".github", "node_modules", "__pycache__", "docs", "doc", "site", "assets", "img", "images",
             "figures", "fig", "test", "tests", "vendor"}

# ----------------------------------------------------------------- what the paper cites

_PATTERNS = [
    ("zenodo", re.compile(r"10\.5281/zenodo\.(\d{4,})|zenodo\.org/(?:records?|record)/(\d{4,})", re.I)),
    ("figshare", re.compile(r"10\.6084/m9\.figshare\.(\d{5,})|figshare\.com/articles/(?:[^\s/]+/)*?(\d{6,})", re.I)),
    ("dryad", re.compile(r"10\.5061/dryad\.([a-z0-9]{4,})", re.I)),
    ("dataverse", re.compile(r"10\.7910/DVN/([A-Z0-9]{6})", re.I)),
    ("osf", re.compile(r"osf\.io/([a-z0-9]{5})\b", re.I)),
    ("github", re.compile(r"github\.com/([A-Za-z0-9][\w.-]{0,38})/([\w.-]{1,100})", re.I)),
    ("geo", re.compile(r"\b(GSE\d{3,7})\b")),
    ("arrayexpress", re.compile(r"\b(E-(?:MTAB|GEOD|MEXP|TABM|ERAD|PROT)-\d{1,6})\b")),
    ("huggingface", re.compile(r"huggingface\.co/datasets/([A-Za-z0-9][\w.-]*/[\w.-]+)", re.I)),
    ("gitlab", re.compile(r"gitlab\.com/([A-Za-z0-9][\w.-]*/[\w.-]+)", re.I)),
    ("url", re.compile(r"(https?://[^\s<>\"'()\[\]]+?\.(?:csv|tsv|xlsx?|zip|txt|json|py|r|ipynb|do)(?:\.gz)?)"
                       r"(?=[\s<>\"')\],;]|\.?$|\.\s)", re.I)),
]
# cited, but not fetched: each says why (shown in the dossier, so a CANNOT BE ASSESSED has its reason on the page)
_LISTED = [
    ("sra", re.compile(r"\b((?:PRJNA|PRJEB|PRJDB)\d{3,}|(?:SRP|SRR|SRX|ERP|ERR|DRP)\d{5,})\b"),
     "raw sequencing reads (SRA/ENA): re-running an analysis from raw reads is out of scope for a review"),
    ("dbgap", re.compile(r"\b(phs\d{6}(?:\.v\d+(?:\.p\d+)?)?)\b"),
     "controlled access (dbGaP): needs an approved data-access request"),
    ("ega", re.compile(r"\b(EGA[SD]\d{11})\b"), "controlled access (EGA): needs an approved data-access request"),
    ("pride", re.compile(r"\b(PXD\d{6})\b"), "raw mass-spectrometry files (PRIDE): too large to re-process here"),
    ("mendeley", re.compile(r"10\.17632/([a-z0-9]{10})", re.I), "Mendeley Data: no public file API to fetch from"),
    ("synapse", re.compile(r"\b(syn\d{6,9})\b"), "Synapse: needs a Synapse account and a signed data-use agreement"),
    ("registry", re.compile(r"\b(NCT\d{8}|ISRCTN\d{8})\b"),
     "trial registration: a protocol record, not data"),
    ("request", re.compile(r"\b(?:available|provided|obtained|shared)\b[^.]{0,80}?\b(?:up)?on\s+(?:reasonable\s+)?request\b",
                           re.I), "available only on request from the authors: nothing public to fetch"),
]
_SI_DOI = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+?\.s\d{3})\b", re.I)  # PLOS-style supplementary files
# a GitHub link is the authors' code only when its sentence says so ("code is available at", "our scripts"); a tool
# the methods used ("using the Multicore-TSNE package (github.com/...)") is not this paper's analysis
_OWN_CODE = re.compile(r"\b(code|scripts?|source files?|repository|repositories|available|availability|reproduc\w*|"
                       r"notebooks?|implementation is|we (?:provide|release|share))\b", re.I)
_GH_NOT_REPO = {"orgs", "topics", "features", "about", "site", "settings", "marketplace", "sponsors", "login"}
_DATA_KINDS = {"zenodo", "figshare", "dryad", "dataverse", "osf", "geo", "si", "arrayexpress", "huggingface", "url"}
_CODE_KINDS = {"github", "gitlab", "zenodo", "figshare", "osf", "url"}
_WHY = {k: why for k, _, why in _LISTED}
_HOSTED = ("zenodo.org", "figshare", "datadryad", "dataverse", "osf.io", "github.com/", "gitlab.com/", "huggingface.co",
           "ebi.ac.uk", "ncbi.nlm.nih.gov")


@dataclass
class Cited:
    kind: str
    key: str            # record id, "owner/repo", accession or DOI
    cite: str           # where the paper (or README) names it
    url: str = ""       # landing page shown in SOURCES.md


@dataclass
class Fetched:
    cited: Cited
    files: list[str] = field(default_factory=list)          # paths relative to the paper folder
    skipped: list[str] = field(default_factory=list)        # "name (reason)"
    error: str = ""


def enabled() -> bool:
    return os.environ.get("PAPERAUDIT_FETCH", "1").strip().lower() not in ("0", "false", "no", "off")


def _compact(text: str) -> str:
    """PDF text breaks DOIs and links across lines: '10.5281/zen- odo.123', 'github.com/ owner/repo'."""
    t = re.sub(r"\b(zen|fig|git|dry|data)-\s*(odo|share|hub|ad|verse)\b", r"\1\2", text, flags=re.I)
    t = re.sub(r"(?<=[/.\-_])\s+(?=\S)", "", t)
    return re.sub(r"\s+(?=[/.](?:\w))", "", t)


def _on_request(text: str) -> str:
    """What a sentence says is available on request: "code", "data" or "data and code"."""
    data = re.search(r"\b(data|datasets?)\b", text, re.I)
    code = re.search(r"\b(code|scripts?|software)\b", text, re.I)
    return "data and code" if data and code else "code" if code else "data"


def cited_resources(doc, readme: str = "", pid: str = "", paper_file: str = "paper.pdf",
                    links: list[tuple[int, str]] | None = None) -> list[Cited]:
    """Repositories the paper names in its own text (never in its reference list) or in the folder's README, plus the
    URIs of the PDF's link annotations on the pages that name a repository."""
    from .model import Kind

    found: dict[tuple[str, str], Cited] = {}

    def add(kind: str, key: str, cite: str, text: str) -> None:
        key = key.strip().rstrip(".,;:)]")
        if kind in ("github", "gitlab") and not ("README" in cite or _OWN_CODE.search(re.sub(r"https?://\S+", " ", text))):
            return
        if kind == "url" and any(h in key.lower() for h in _HOSTED):  # a file link inside a repository handled above
            return
        if kind == "gitlab":
            key = re.sub(r"\.git$|/-/.*$", "", key)
        if kind == "github":
            owner, _, repo = key.partition("/")
            repo = re.sub(r"\.git$|\.[A-Z][a-z]+$", "", repo)  # "tool.The" — the next sentence glued on
            if owner.lower() in _GH_NOT_REPO or not repo:
                return
            key = f"{owner}/{repo}"
        k = (kind, key.lower())
        if k not in found:
            found[k] = Cited(kind, key, cite)

    def scan(text: str, cite: str, context: str = "") -> None:
        context = context or text
        t = _compact(text)
        for kind, rx in _PATTERNS:
            for m in rx.finditer(t):
                if kind == "github":
                    add(kind, f"{m.group(1)}/{m.group(2)}", cite, context)
                else:
                    add(kind, next(g for g in m.groups() if g), cite, context)
        for m in _SI_DOI.finditer(t):
            add("si", m.group(1), cite, context)
        for kind, rx, _ in _LISTED:
            if kind == "request" and not re.search(r"\b(data|datasets?|code|scripts?|software)\b\b", text, re.I):
                continue  # reagents or strains on request: not what a review re-runs
            for m in rx.finditer(t if kind != "request" else text):
                add(kind, _on_request(text) if kind == "request" else m.group(1), cite, context)

    for s in getattr(doc, "sentences", []):
        if s.kind == Kind.REFERENCE or str(s.section).lower() in ("references", "bibliography", "literature cited"):
            continue
        scan(s.text, f"[{pid} · {paper_file} · p. {s.page} · {s.section} · sentence {s.id}]")
    hosts = ("github", "gitlab", "zenodo", "figshare", "dryad", "osf", "dataverse", "huggingface")
    for page, uri in links or []:  # a link annotation: cited by the sentence of its page that names it or its host
        tail = _compact(uri).split("//")[-1][:30].lower()
        host = next((h for h in hosts if h in uri.lower()), "")
        here = [x for x in getattr(doc, "sentences", []) if x.page == page and x.kind != Kind.REFERENCE
                and str(x.section).lower() not in ("references", "bibliography", "literature cited")]
        best = (next((x for x in here if tail in _compact(x.text).lower()), None)
                or next((x for x in here if host and host in x.text.lower()), None))
        if best is not None:
            scan(uri, f"[{pid} · {paper_file} · p. {best.page} · {best.section} · sentence {best.id}]", best.text)
    for i, line in enumerate(readme.splitlines(), 1):
        scan(line, f"[{pid} · README.md · line {i}]")
    return list(found.values())


def pdf_links(pdf: Path) -> list[tuple[int, str]]:
    """(page, uri) of the PDF's link annotations: exact URLs that the text layer may break."""
    try:
        import fitz  # PyMuPDF
    except Exception:
        return []
    out = []
    try:
        with fitz.open(pdf) as d:
            for i, page in enumerate(d, 1):
                for ln in page.get_links():
                    if ln.get("uri"):
                        out.append((i, ln["uri"]))
    except Exception:
        return []
    return out


# ----------------------------------------------------------------- download helpers

class _Budget:
    def __init__(self) -> None:
        self.t0 = time.time()
        self.bytes = 0
        self.files = 0

    def left(self) -> bool:
        return time.time() - self.t0 < TIME_BUDGET and self.bytes < MAX_TOTAL and self.files < MAX_FILES


def _get(url: str, **kw):
    import requests

    return requests.get(url, headers=UA, timeout=TIMEOUT, **kw)


def _json(url: str):
    import requests

    try:
        r = _get(url)
    except requests.Timeout:  # repositories are slow at times: one more try, with more time
        r = requests.get(url, headers=UA, timeout=2 * TIMEOUT)
    r.raise_for_status()
    return r.json()


def _safe_name(name: str) -> str:
    name = name.replace("\\", "/").split("/")[-1]
    return re.sub(r"[^\w.\-+ ()]", "_", name)[:120] or "file"


def _keep(name: str) -> bool:
    n = name.lower()
    if n.endswith(".gz"):
        n = n[:-3]
    return Path(n).suffix in KEEP or n.endswith(".zip")


def _download(url: str, dst: Path, size: int | None, budget: _Budget, rec: Fetched, folder: Path) -> None:
    name = dst.name
    if not _keep(name):
        rec.skipped.append(f"{name} (not a table, text or code file)")
        return
    limit = MAX_ZIP if name.lower().endswith(".zip") else MAX_FILE
    if size is not None and size > limit:
        rec.skipped.append(f"{name} ({size / 1e6:.0f} MB: over the {limit // 2**20} MB limit)")
        return
    if not budget.left():
        rec.skipped.append(f"{name} (time or size budget for this paper used up)")
        return
    try:
        r = _get(url, stream=True)
        r.raise_for_status()
        buf = io.BytesIO()
        for chunk in r.iter_content(65536):
            buf.write(chunk)
            if buf.tell() > limit:
                rec.skipped.append(f"{name} (over the {limit // 2**20} MB limit)")
                return
        data = buf.getvalue()
    except Exception as e:
        rec.skipped.append(f"{name} (download failed: {type(e).__name__})")
        return
    if data[:15].lower().lstrip().startswith((b"<!doctype html", b"<html")):
        rec.skipped.append(f"{name} (the link returned a web page, not the file)")
        return
    budget.bytes += len(data)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if name.lower().endswith(".zip"):
        _unzip(data, dst.with_suffix(""), budget, rec, folder)
        return
    if name.lower().endswith(".gz"):
        try:
            data = gzip.decompress(data)
        except Exception:
            rec.skipped.append(f"{name} (not a readable gzip file)")
            return
        if len(data) > MAX_FILE:
            rec.skipped.append(f"{name} (over the {MAX_FILE // 2**20} MB limit once unpacked)")
            return
        dst = dst.with_suffix("")
    dst.write_bytes(data)
    budget.files += 1
    rec.files.append(dst.relative_to(folder).as_posix())


def _unzip(data: bytes, root: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except Exception:
        rec.skipped.append(f"{root.name}.zip (not a readable zip file)")
        return
    names = [i.filename.replace("\\", "/") for i in z.infolist()]
    tops = {n.split("/", 1)[0] for n in names}
    strip = len(tops) == 1 and all("/" in n for n in names)  # GitHub archives: repo-main/...
    for info in z.infolist():
        parts = [p for p in info.filename.replace("\\", "/").split("/") if p]
        if strip:
            parts = parts[1:]
        if info.is_dir() or not parts or any(p in ("..", ".") for p in parts):
            continue
        if any(p.lower() in SKIP_DIRS or p.startswith(".") for p in parts[:-1]) or parts[-1].startswith("."):
            continue
        if not _keep(parts[-1]) or parts[-1].lower().endswith((".zip", ".gz")):
            continue
        if info.file_size > MAX_FILE:
            rec.skipped.append(f"{'/'.join(parts)} ({info.file_size / 1e6:.0f} MB: over the limit)")
            continue
        if not budget.left():
            rec.skipped.append(f"{'/'.join(parts)} (time or size budget for this paper used up)")
            break
        dst = root.joinpath(*[_safe_name(p) for p in parts])
        if len(str(dst)) > 240:  # Windows path limit
            rec.skipped.append(f"{'/'.join(parts)} (path too long)")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(z.read(info))
        budget.bytes += info.file_size
        budget.files += 1
        rec.files.append(dst.relative_to(folder).as_posix())


# ----------------------------------------------------------------- one source each

def _zenodo(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    c.url = f"https://zenodo.org/records/{c.key}"
    try:
        meta = _json(f"https://zenodo.org/api/records/{c.key}")
    except Exception:  # a concept DOI: its latest version
        hits = _json(f"https://zenodo.org/api/records?q=conceptrecid:{c.key}&sort=mostrecent&size=1")
        meta = (hits.get("hits", {}).get("hits") or [{}])[0]
    if (meta.get("metadata") or {}).get("access_right") in ("restricted", "closed", "embargoed"):
        rec.error = f"{meta['metadata']['access_right']} access on Zenodo"
        return
    if not meta.get("files"):
        rec.error = "no files listed on Zenodo"
    for f in meta.get("files", []):
        name = f.get("key") or f.get("filename") or ""
        url = (f.get("links") or {}).get("self") or (f.get("links") or {}).get("download")
        if url:
            _download(url, base / _safe_name(name), f.get("size"), budget, rec, folder)


def _figshare(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    meta = _json(f"https://api.figshare.com/v2/articles/{c.key}")
    c.url = meta.get("url_public_html") or f"https://figshare.com/articles/{c.key}"
    for f in meta.get("files", []):
        _download(f["download_url"], base / _safe_name(f.get("name", "")), f.get("size"), budget, rec, folder)


def _dryad(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    from urllib.parse import quote

    doi = f"doi:10.5061/dryad.{c.key}"
    c.url = f"https://datadryad.org/dataset/{doi}"
    api = "https://datadryad.org"
    ds = _json(f"{api}/api/v2/datasets/{quote(doi, safe='')}")
    ver = ds["_links"]["stash:version"]["href"]
    files = _json(f"{api}{ver}/files")
    for f in files.get("_embedded", {}).get("stash:files", []):
        href = f.get("_links", {}).get("stash:download", {}).get("href")
        if href:
            _download(api + href, base / _safe_name(f.get("path", "")), f.get("size"), budget, rec, folder)


def _dataverse(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    pid = f"doi:10.7910/DVN/{c.key.upper()}"
    c.url = f"https://dataverse.harvard.edu/dataset.xhtml?persistentId={pid}"
    meta = _json(f"https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId={pid}")
    for f in meta.get("data", {}).get("latestVersion", {}).get("files", []):
        df = f.get("dataFile", {})
        name = df.get("originalFileName") or df.get("filename") or ""
        if df.get("restricted") or f.get("restricted"):
            rec.skipped.append(f"{name} (restricted access)")
            continue
        _download(f"https://dataverse.harvard.edu/api/access/datafile/{df.get('id')}?format=original",
                  base / _safe_name(name), df.get("originalFileSize") or df.get("filesize"), budget, rec, folder)


def _osf(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    c.url = f"https://osf.io/{c.key}/"

    def walk(url: str, sub: Path, depth: int) -> None:
        while url and budget.left():
            page = _json(url)
            for it in page.get("data", []):
                a = it.get("attributes", {})
                if a.get("kind") == "folder" and depth < 3:
                    walk(it["relationships"]["files"]["links"]["related"]["href"], sub / _safe_name(a["name"]),
                         depth + 1)
                elif a.get("kind") == "file":
                    _download(it["links"]["download"], sub / _safe_name(a["name"]), a.get("size"), budget, rec,
                              folder)
            url = (page.get("links") or {}).get("next")

    try:
        walk(f"https://api.osf.io/v2/nodes/{c.key}/files/osfstorage/", base, 0)
    except Exception:  # a file guid, not a project
        meta = _json(f"https://api.osf.io/v2/files/{c.key}/")
        a = meta["data"]["attributes"]
        _download(meta["data"]["links"]["download"], base / _safe_name(a["name"]), a.get("size"), budget, rec,
                  folder)


def _github(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    c.url = f"https://github.com/{c.key}"
    meta = _json(f"https://api.github.com/repos/{c.key}")
    if meta.get("size", 0) * 1024 > 4 * MAX_TOTAL:
        rec.skipped.append(f"repository ({meta['size'] / 1024:.0f} MB: too large to fetch)")
        return
    branch = meta.get("default_branch", "main")
    try:
        r = _get(f"https://codeload.github.com/{c.key}/zip/refs/heads/{branch}")
        r.raise_for_status()
    except Exception as e:
        rec.error = f"download failed ({type(e).__name__})"
        return
    budget.bytes += len(r.content) // 4  # a zip of code: mostly skipped files
    _unzip(r.content, base, budget, rec, folder)


def _geo(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    acc = c.key.upper()
    stub = acc[:-3] + "nnn"
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{stub}/{acc}/suppl/"
    c.url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}"
    r = _get(url)
    if r.status_code == 404:
        rec.error = "no supplementary files on GEO"
        return
    r.raise_for_status()
    names = sorted(set(re.findall(r'href="([^"?/][^"/]*)"', r.text)))
    for n in names:
        if n.lower() == "filelist.txt":  # the listing of the raw archive, not data
            continue
        if n.lower().endswith(".tar"):
            rec.skipped.append(f"{n} (tar archive of raw files: not fetched)")
            continue
        _download(url + n, base / _safe_name(n), None, budget, rec, folder)


def _arrayexpress(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    """ArrayExpress / BioStudies: the processed files of the record (raw reads are skipped by type)."""
    c.url = f"https://www.ebi.ac.uk/biostudies/arrayexpress/studies/{c.key}"
    info = _json(f"https://www.ebi.ac.uk/biostudies/api/v1/studies/{c.key}/info")
    if not info.get("isPublic", True):
        rec.error = "not public on ArrayExpress"
        return
    url = (info.get("httpLink") or "").rstrip("/") + "/Files/"
    r = _get(url)
    r.raise_for_status()
    names = sorted(set(re.findall(r'href="([^"?/][^"/]*)"', r.text)))
    if not names:
        rec.error = "no files listed on ArrayExpress"
    for n in names:
        _download(url + n, base / _safe_name(n), None, budget, rec, folder)


def _huggingface(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    c.url = f"https://huggingface.co/datasets/{c.key}"
    tree = _json(f"https://huggingface.co/api/datasets/{c.key}/tree/main?recursive=true")
    for f in tree:
        path = f.get("path", "")
        if f.get("type") != "file" or any(p.startswith(".") for p in path.split("/")):
            continue
        _download(f"https://huggingface.co/datasets/{c.key}/resolve/main/{path}", base / _safe_name(path),
                  f.get("size"), budget, rec, folder)


def _gitlab(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    from urllib.parse import quote

    c.url = f"https://gitlab.com/{c.key}"
    pid = quote(c.key, safe="")
    meta = _json(f"https://gitlab.com/api/v4/projects/{pid}?statistics=true")
    size = (meta.get("statistics") or {}).get("repository_size") or 0
    if size > 4 * MAX_TOTAL:
        rec.skipped.append(f"repository ({size / 1e6:.0f} MB: too large to fetch)")
        return
    r = _get(f"https://gitlab.com/api/v4/projects/{pid}/repository/archive.zip")
    r.raise_for_status()
    budget.bytes += len(r.content) // 4
    _unzip(r.content, base, budget, rec, folder)


def _url(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    """A direct link to a file (a table, an archive, a script) written in the paper."""
    from urllib.parse import unquote, urlparse

    c.url = c.key
    _download(c.key, base / _safe_name(unquote(urlparse(c.key).path)), None, budget, rec, folder)


def _si(c: Cited, base: Path, budget: _Budget, rec: Fetched, folder: Path) -> None:
    """A supplementary file DOI (PLOS: 10.1371/journal.pone.0178489.s001): the DOI resolves to the file itself."""
    c.url = f"https://doi.org/{c.key}"
    try:
        r = _get(c.url, allow_redirects=True, stream=True)
        r.raise_for_status()
    except Exception as e:
        rec.error = f"download failed ({type(e).__name__})"
        return
    cd = r.headers.get("content-disposition", "")
    m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)', cd)
    from urllib.parse import urlparse

    tail = urlparse(r.url).path.rsplit("/", 1)[-1]
    name = m.group(1) if m else tail if "." in tail else c.key.split("/")[-1]
    r.close()
    if "text/html" in r.headers.get("content-type", "") and not m:
        rec.skipped.append(f"{c.key} (resolves to a web page, not a file)")
        return
    _download(r.url, base / _safe_name(name), int(r.headers.get("content-length") or 0) or None, budget, rec, folder)


_FETCHERS = {"zenodo": _zenodo, "figshare": _figshare, "dryad": _dryad, "dataverse": _dataverse, "osf": _osf,
             "github": _github, "geo": _geo, "si": _si, "arrayexpress": _arrayexpress,
             "huggingface": _huggingface, "gitlab": _gitlab, "url": _url}


# ----------------------------------------------------------------- the folder

def _has(folder: Path, exts: set[str]) -> bool:
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts and p.name.lower() not in ("readme.md", "readme.txt", "sources.csv"):
            return True
    return False


def plan(folder: Path, doc, paper_rel: str) -> list[Cited]:
    """The cited resources worth fetching for this folder: data repositories when it has no data tables, code
    repositories when it has no code; at most MAX_SOURCES, the paper's own data-availability mentions first."""
    readme = ""
    for n in ("README.md", "README.txt", "readme.md"):
        if (folder / n).exists():
            readme = (folder / n).read_text(encoding="utf-8", errors="replace")
            break
    links = pdf_links(folder / paper_rel) if paper_rel.lower().endswith(".pdf") else []
    cited = cited_resources(doc, readme, folder.name, paper_rel, links)
    from .runcode import missing_inputs

    # data is fetched when the folder has none, or when the authors' scripts read files the folder lacks
    need_data = not _has(folder, DATA_EXT - {".txt"}) or bool(missing_inputs(folder))
    need_code = not _has(folder, CODE_EXT)
    keep = [c for c in cited if (need_data and c.kind in _DATA_KINDS) or (need_code and c.kind in _CODE_KINDS)]
    # supplementary files of the paper itself: one DOI each, they count as one source together
    si = [c for c in keep if c.kind == "si"][:15]
    rest = [c for c in keep if c.kind != "si"]
    rest.sort(key=lambda c: ("availab" not in c.cite and "README" not in c.cite, c.kind == "geo"))
    # cited but not fetchable (controlled access, raw reads, on request): listed with the reason, no network
    listed = [c for c in cited if c.kind in _WHY and (need_data or need_code)][:10]
    return rest[:MAX_SOURCES] + si + listed


def fetch_into(folder: Path, cited: list[Cited]) -> list[Fetched]:
    budget = _Budget()
    out = []
    for c in cited:
        rec = Fetched(c)
        tag = (c.kind + "_" + re.sub(r"[^\w.-]", "_", c.key.split("/")[-1]))[:40]
        base = folder / "fetched" / tag
        if c.kind in _WHY:
            rec.error = _WHY[c.kind]
            c.url = c.url or _landing(c)
        elif not budget.left():
            rec.error = "time or size budget for this paper used up"
        else:
            try:
                _FETCHERS[c.kind](c, base, budget, rec, folder)
            except Exception as e:
                rec.error = f"{type(e).__name__}: {str(e)[:120]}"
        if c.kind == "si" and not rec.files and not rec.error:
            rec.error = "nothing kept"
        out.append(rec)
    return out


def _landing(c: Cited) -> str:
    return {"sra": f"https://www.ncbi.nlm.nih.gov/bioproject/?term={c.key}",
            "dbgap": f"https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id={c.key}",
            "ega": f"https://ega-archive.org/search/{c.key}", "pride": f"https://www.ebi.ac.uk/pride/archive/projects/{c.key}",
            "mendeley": f"https://data.mendeley.com/datasets/{c.key}", "synapse": f"https://www.synapse.org/#!Synapse:{c.key}",
            "registry": (
                f"https://clinicaltrials.gov/study/{c.key}" if c.key.startswith("NCT") else f"https://www.isrctn.com/{c.key}"),
            }.get(c.kind, "")


def manifest(recs: list[Fetched]) -> str:
    L = ["# Fetched by paperaudit", "",
         "Public resources the paper itself cites (rule 5(a)(ii)); nothing else was searched for.", ""]
    for r in recs:
        c = r.cited
        L.append(f"## {c.kind}: {c.key}")
        L.append(f"- source: {c.url or c.key}")
        L.append(f"- cited at: {c.cite}")
        L += [f"- file: {f}" for f in r.files]
        L += [f"- not fetched: {s}" for s in r.skipped]
        if r.error:
            L.append(f"- error: {r.error}")
        L.append("")
    return "\n".join(L)


def summary(recs: list[Fetched]) -> list[dict]:
    """For the dossier: one entry per cited source."""
    return [{"kind": r.cited.kind, "key": r.cited.key, "url": r.cited.url, "cite": r.cited.cite,
             "files": r.files, "skipped": r.skipped, "error": r.error} for r in recs]


def stage(folder: Path, scratch: Path, log=print) -> tuple[Path, list[dict]]:
    """A copy of `folder` with fetched/ added, when the paper cites something its folder lacks; otherwise `folder`
    itself. Returns (folder to review, summary). Never raises: any failure leaves the folder as it is."""
    try:
        from .dossier import find_paper
        from .ingest import load

        paper = find_paper(folder)
        if paper is None:
            return folder, []
        rel = paper.relative_to(folder).as_posix()
        cited = plan(folder, load(paper), rel)
        if not cited:
            return folder, []
        dst = scratch / folder.name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(folder, dst)
        t0 = time.time()
        recs = fetch_into(dst, cited)
        got = sum(len(r.files) for r in recs)
        (dst / "fetched").mkdir(exist_ok=True)
        (dst / "fetched" / "SOURCES.md").write_text(manifest(recs), encoding="utf-8")
        (dst / "fetched" / "summary.json").write_text(json.dumps(summary(recs), indent=1), encoding="utf-8")
        log(f"  {folder.name}: fetched {got} file(s) from {len(recs)} cited source(s) in {time.time() - t0:.0f}s")
        return dst, summary(recs)
    except Exception as e:
        log(f"  {folder.name}: fetching cited resources failed ({type(e).__name__}: {e}); folder used as it is")
        return folder, []


def scratch_dir() -> Path:
    return Path(tempfile.mkdtemp(prefix="paperaudit_fetched_"))


def load_summary(folder: Path) -> list[dict]:
    p = folder / "fetched" / "summary.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    except Exception:
        return []
