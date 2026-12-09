"""Download a random, reproducible sample of open-access research papers (PDF).

Sources: PLOS (biomedical and social science, OA research articles) and arXiv (CS, stats, q-bio, physics, econ).
The sample is drawn with a seed so the selection is not hand-picked.

  python bench/fetch_papers.py --seed 7 --plos 14 --arxiv 14 --out papers
"""

from __future__ import annotations

import argparse
import json
import random
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

UA = {"User-Agent": "paperaudit-benchmark/0.1 (research tool)"}
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
SKIP = re.compile(r"\b(editorial|review|erratum|correction|retraction|commentary|protocol|letter|"
                  r"perspective|case report|meta-analysis)\b", re.I)
ARXIV_CATS = ["cs.LG", "cs.CL", "cs.CV", "stat.ME", "stat.AP", "q-bio.QM", "q-bio.NC", "econ.EM",
              "physics.soc-ph", "astro-ph.EP", "cond-mat.mtrl-sci", "eess.SP"]


def get(url, **kw):
    for attempt in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=90, **kw)
            if r.status_code == 200:
                return r
            if r.status_code in (429, 500, 502, 503):
                time.sleep(3 * (attempt + 1))
                continue
            return r
        except requests.RequestException:
            time.sleep(3 * (attempt + 1))
    return None


def pmc_candidates(rng: random.Random, n: int) -> list[dict]:
    """Biomedical / life / social science: PLOS research articles (PMC blocks automated PDF downloads)."""
    out = []
    for _ in range(n * 2):
        y = rng.randint(2016, 2025)
        start = rng.randint(0, 20000)
        q = (f'article_type:"Research Article" AND doc_type:full AND '
             f'publication_date:[{y}-01-01T00:00:00Z TO {y}-12-31T23:59:59Z]')
        r = get("https://api.plos.org/search", params={"q": q, "fl": "id,title_display,journal",
                                                       "rows": 3, "start": start, "wt": "json"})
        if not r or r.status_code != 200:
            continue
        for x in r.json().get("response", {}).get("docs", []):
            t = re.sub(r"<[^>]+>", "", x.get("title_display", ""))
            if not SKIP.search(t):
                out.append({"id": x["id"], "title": t, "source": "plos", "venue": x.get("journal", ""), "year": y})
        time.sleep(1)
        if len(out) >= n * 3:
            break
    rng.shuffle(out)
    return out


def arxiv_candidates(rng: random.Random, n: int) -> list[dict]:
    out = []
    ns = {"a": "http://www.w3.org/2005/Atom"}
    cats = ARXIV_CATS[:]
    rng.shuffle(cats)
    for cat in (cats * 3)[: n * 2]:
        start = rng.randint(0, 3000)
        r = get("http://export.arxiv.org/api/query",
                params={"search_query": f"cat:{cat}", "start": start, "max_results": 5,
                        "sortBy": "submittedDate", "sortOrder": "descending"})
        if not r or r.status_code != 200:
            continue
        for e in ET.fromstring(r.content).findall("a:entry", ns):
            aid = e.find("a:id", ns).text.rsplit("/abs/", 1)[-1]
            title = " ".join(e.find("a:title", ns).text.split())
            if not SKIP.search(title):
                out.append({"id": aid, "title": title, "source": "arxiv", "venue": cat})
        time.sleep(3.1)  # arXiv API etiquette
    rng.shuffle(out)
    return out


def download(item: dict, out: Path) -> Path | None:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", item["id"])
    p = out / f"{item['source']}_{safe}.pdf"
    if p.exists() and p.stat().st_size > 20_000:
        return p
    if item["source"] == "plos":
        urls = [f"https://journals.plos.org/plosone/article/file?id={item['id']}&type=printable"]
    else:
        urls = [f"https://arxiv.org/pdf/{item['id']}"]
    for u in urls:
        r = get(u, allow_redirects=True)
        if r is not None and r.status_code == 200 and r.content[:5] == b"%PDF-" and len(r.content) < 40_000_000:
            p.write_bytes(r.content)
            return p
        time.sleep(1)
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--plos", type=int, default=14)
    ap.add_argument("--arxiv", type=int, default=14)
    ap.add_argument("--out", default="papers")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    have = {m["id"] for m in manifest}
    for want, cands in ((a.plos, pmc_candidates(rng, a.plos)), (a.arxiv, arxiv_candidates(rng, a.arxiv))):
        got = 0
        for c in cands:
            if got >= want:
                break
            if c["id"] in have:
                continue
            p = download(c, out)
            if p:
                c["file"] = p.name
                c["seed"] = a.seed
                manifest.append(c)
                have.add(c["id"])
                got += 1
                print("ok", p.name, "|", c["title"][:80], flush=True)
                manifest_path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(manifest)} papers in {out}")


if __name__ == "__main__":
    main()
