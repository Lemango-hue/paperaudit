"""Collection summary: what the dossiers say together.

  * studies that share data    - the same cohort, dataset, accession number or data file in two papers
  * shared authorship          - the same research group behind two papers (not a conflict, but context)
  * conflicting findings       - claims of two papers about the same entity (gene, cohort, condition)
                                 that point in opposite directions; checked by the model when one is
                                 available, by direction words otherwise (reported as "possible")
  * further evidence needed    - what each dossier could not assess, grouped
"""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

from .llm import LLM, warn
from .model import Document, Kind

_COHORT = re.compile(
    r"\b((?:[A-Z][A-Za-z'’-]+\s+){0,5}(?:Heart|Health|Aging|Ageing|Memory|Orders|Offspring|Cancer|Genome|Brain)?\s*"
    r"(?:Study|Studies|Cohort|Project|Trial|Consortium|Biobank|Registry|Database|Atlas|Initiative|Program))\b")
_ACCESSION = re.compile(r"\b(GSE\d{3,}|GSM\d{3,}|phs\d{6}|syn\d{5,}|PRJ[NE][A-Z]?\d+|SR[APRX]\d{5,}|EGA[SD]\d+|"
                        r"E-MTAB-\d+|TCGA(?:-[A-Z]{2,4})?|ADNI|UK Biobank|ROSMAP|GTEx|ENCODE|dbGaP|CCLE|COSMIC|"
                        r"1000 Genomes|gnomAD|ClinVar|Bioconductor)\b")
_ACRONYM_DEF = re.compile(r"\(([A-Z][A-Za-z]{2,10})\)")
_GENE = re.compile(r"\b([A-Z][A-Z0-9]{1,6}\d[A-Z0-9]*|APOE|TREM2|TP53|EGFR|PTEN|KRAS|BRAF|IDH1|IDH2|MYC|ERBB2|CDKN2A|"
                   r"NF1|RB1|PIK3CA|APP|PSEN1|PSEN2|MAPT|BRCA1|BRCA2|TCF7L2)\b")
_STOP_ENT = {"The Study", "This Study", "Our Study", "Study", "Project", "Program", "Database", "Trial", "Cohort",
             "Consortium", "Registry", "Atlas", "Initiative", "Health", "Science", "Nature", "DNA", "RNA", "PCR",
             "USA", "COVID", "II", "III", "IV"}

_UP = re.compile(r"\b(increase[sd]?|higher|elevated|upregulat\w*|up-regulat\w*|greater|more|improv\w*|"
                 r"associated with (?:an? )?(?:increased|higher|greater)|risk factor|positive(?:ly)? associat\w*)\b", re.I)
_DOWN = re.compile(r"\b(decrease[sd]?|lower|reduced|downregulat\w*|down-regulat\w*|less|fewer|protective|"
                   r"negative(?:ly)? associat\w*|no (?:significant )?(?:association|difference|effect)|"
                   r"not associated|did not (?:improve|differ|predict))\b", re.I)


_DATA_WORDS = re.compile(r"\b(data(?:set|base)?s?|survey|cohort|study|registry|biobank|consortium|trial|repository|"
                         r"archive|panel|census|records)\b", re.I)
_NOT_DATA = {"XLSX", "XLS", "CSV", "TSV", "JSON", "HTML", "STEM", "ANOVA", "GWAS", "MANOVA", "ANCOVA", "SNPS", "PDF",
             "DOCX", "TIFF", "RMSE", "AUROC", "LASSO", "PLOS", "NCBI", "WHO"}


def _entities(doc: Document) -> dict[str, list[str]]:
    """entity -> sentence ids where the paper mentions it."""
    out: dict[str, list[str]] = defaultdict(list)
    for s in doc.sentences:
        if s.kind not in (Kind.TEXT, Kind.CAPTION, Kind.TABLE) or s.section == "references":
            continue
        for m in _COHORT.finditer(s.text):
            name = re.sub(r"\s+", " ", m.group(1)).strip()
            if len(name.split()) >= 2 and name not in _STOP_ENT and not name.lower().startswith(("in ", "the ", "this ")):
                out[name].append(s.id)
        for m in _ACCESSION.finditer(s.text):
            out[m.group(1)].append(s.id)
        for m in _ACRONYM_DEF.finditer(s.text):
            a = m.group(1)
            # an acronym names a shared dataset only where the sentence defining it speaks of data ("the Destinations
            # of Leavers survey (DLHE)"), never a field or a file format ("science ... (STEM)", "(XLSX)")
            if a.isupper() and len(a) >= 4 and a not in _STOP_ENT and a not in _NOT_DATA and _DATA_WORDS.search(s.text):
                out[a].append(s.id)
    return out


def _genes(doc: Document) -> dict[str, list[str]]:
    out: dict[str, list[str]] = defaultdict(list)
    for s in doc.sentences:
        if s.kind in (Kind.TEXT, Kind.CAPTION) and s.section not in ("references", "acknowledgments"):
            for m in _GENE.finditer(s.text):
                g = m.group(1)
                if g not in _STOP_ENT and not re.fullmatch(r"[A-Z]\d+", g):
                    out[g].append(s.id)
    return out


_INSTITUTION = re.compile(r"\b(Department|University|Institute|Center|Centre|School|Engineering|Genetics|Medicine|"
                          r"Medical|Cancer|Hughes|Johns|Hopkins|Biology|Sciences?|Health|Research|Foundation|"
                          r"Hospital|Clinical|Molecular|Computational|Pathology|Oncology|Neurology|Neurosurgery|"
                          r"Biomedical|Therapeutics|Ludwig|Kimmel|Howard|Laboratory|College|Program|Division|"
                          r"National|Memorial|General|Massachusetts|Broad|Harvard|Technology|Avenue|Street|Road|"
                          r"United|Kingdom|States|Republic|America|Germany|France|Canada|Australia|Netherlands|"
                          r"Switzerland|Sweden|Norway|Denmark|Japan|China|Korea|Italy|Spain|Poland|Uganda|Kenya|"
                          r"Africa|India|Brazil|Mexico|Belgium|Austria|Finland|Ireland|Scotland|England|Wales)\b")


def _authors(doc: Document) -> set[str]:
    names = set()
    for s in doc.sentences:
        if s.page > 1 and s.section != "front matter":
            continue
        if s.section in ("front matter", "abstract", "introduction") and re.search(r"\d,|\d\*|,\s*Ph\.?D|M\.D\.", s.text):
            for m in re.finditer(r"\b([A-Z][a-z]+(?:[- ][A-Z]\.)*\s+(?:[A-Z]\.\s*)*[A-Z][a-z]+(?:-[A-Z][a-z]+)?)", s.text):
                n = m.group(1).strip()
                if 2 <= len(n.split()) <= 4 and not _INSTITUTION.search(n):
                    names.add(re.sub(r"\s+", " ", n))
    return names


def _file_hashes(folder: Path) -> dict[str, str]:
    out = {}
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix.lower() not in (".md",) and p.stat().st_size > 0:
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            out[h] = p.relative_to(folder).as_posix()
    return out


CONFLICT_SYSTEM = """You compare findings from two scientific papers about the same entity.
Say whether they CONFLICT (cannot both be true as stated), are CONSISTENT, or are UNRELATED (different questions).
Be strict: different populations or measures are not a conflict unless the papers claim the same thing with opposite results.
Answer with JSON only: {"relation": "conflict|consistent|unrelated", "why": "one sentence"}"""


_KEY_SECTIONS = ("abstract", "results", "discussion", "conclusion", "body", "introduction")


def _norm_accession(a: str) -> str:
    a = re.sub(r"^(phs\d{6})\.v\d+(?:\.p\d+)?$", r"\1", a)
    return a


def _folder_entities(folder: Path) -> dict[str, list[str]]:
    """Datasets named in the folder's own files (README, R documentation, text), cited by file and line."""
    out: dict[str, list[str]] = defaultdict(list)
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".md", ".rd", ".txt") and p.name.upper() != "DESCRIPTION":
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        rel = p.relative_to(folder).as_posix()
        for ln, line in enumerate(lines, 1):
            clean = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 \2", line)
            found = {m.group(1) for m in _ACCESSION.finditer(clean)}
            found |= {re.sub(r"\s+", " ", m.group(1)).strip() for m in _COHORT.finditer(clean)
                      if len(m.group(1).split()) >= 2}
            found |= set(re.findall(r"\b(phs\d{6}(?:\.v\d+(?:\.p\d+)?)?|syn\d{5,}|GSE\d{3,})\b", clean))
            for e in found:
                e = _norm_accession(e)
                if e not in _STOP_ENT and not e.lower().startswith(("the ", "this ", "in ")):
                    out[e].append(f"{rel}, line {ln}")
    return out


def _content(text: str) -> set[str]:
    from .retrieve import tokens

    return {t for t in tokens(text) if len(t) > 3}


def _direction(text: str) -> int:
    """+1 increase / higher / associated, -1 decrease / lower / no association, 0 unclear or both."""
    up, down = bool(_UP.search(text)), bool(_DOWN.search(text))
    m = re.search(r"\b(?:odds|hazard|risk) ratio[^0-9]{0,20}(\d+\.\d+)", text, re.I)
    if m:
        v = float(m.group(1))
        up, down = (up or v > 1, down or v < 1)
    return 0 if up == down else (1 if up else -1)


def _topics(d: dict, doc) -> dict[str, list[dict]]:
    """topic -> findings of this paper about it (its main claims first, then key-section sentences)."""
    out: dict[str, list[dict]] = defaultdict(list)
    for c in d.get("claims", []):
        for m in set(_GENE.findall(c["claim"])) | {m.group(1) for m in _COHORT.finditer(c["claim"])}:
            out[m].append({"finding": c["claim"], "cite": (c.get("stated_at") or [""])[0]})
    if doc is not None:
        for s in doc.sentences:
            if s.kind != Kind.TEXT or s.section not in _KEY_SECTIONS:
                continue
            for g in set(_GENE.findall(s.text)):
                if g not in _STOP_ENT and not re.fullmatch(r"[A-Z]\d+", g) and len(out[g]) < 6:
                    out[g].append({"finding": s.text, "cite": f"[{d['paper_id']} · p. {s.page} · {s.section} · sentence {s.id}]"})
    return out


def summarize_collection(dossiers: list[dict], root: Path, llm: LLM | None = None, sources: dict | None = None,
                         folders: dict | None = None) -> dict:
    """folders: paper_id -> the folder reviewed, when it is not root/<paper_id> (a copy with fetched/ files)."""
    folders = folders or {}
    docs = {d["paper_id"]: d.get("_doc") for d in dossiers}
    pids = [d["paper_id"] for d in dossiers]

    def cite(pid: str, sid: str) -> str:
        s = docs[pid].get(sid) if docs.get(pid) is not None else None
        return f"[{pid} · p. {s.page} · {s.section} · sentence {sid}]" if s else f"[{pid} · {sid}]"

    # ---- shared data: cohorts / datasets / accessions named by two or more papers (text, README, docs)
    named: dict[str, dict[str, str]] = defaultdict(dict)  # entity (lower) -> paper -> first citation
    labels: dict[str, str] = {}
    for pid in pids:
        if docs.get(pid) is not None:
            for k, sids in _entities(docs[pid]).items():
                k2 = _norm_accession(k)
                labels.setdefault(k2.lower(), k2)
                named[k2.lower()].setdefault(pid, cite(pid, sids[0]))
        for k, where in _folder_entities(folders.get(pid, root / pid)).items():
            labels.setdefault(k.lower(), k)
            named[k.lower()].setdefault(pid, f"[{pid} · {where[0]}]")
    shared = []
    for key, by in sorted(named.items()):
        if len(by) >= 2:
            shared.append({"dataset": labels[key], "papers": sorted(by), "cites": [by[p] for p in sorted(by)]})
    hashes = defaultdict(list)
    for pid in pids:
        for h, rel in _file_hashes(folders.get(pid, root / pid)).items():
            hashes[h].append((pid, rel))
    for h, lst in hashes.items():
        if len({p for p, _ in lst}) >= 2:
            shared.append({"dataset": f"identical file ({lst[0][1]})", "papers": sorted({p for p, _ in lst}),
                           "cites": [f"[{p} · {r}]" for p, r in lst]})
    by_url = defaultdict(set)
    for f, r in (sources or {}).items():
        url = (r.get("source_url") or "").split("#")[0].rstrip("/")
        pid = f.split("/")[0]
        if url and pid in pids and not f.lower().endswith(".pdf"):
            by_url[url].add((pid, f))
    for url, lst in by_url.items():
        if len({p for p, _ in lst}) >= 2:
            shared.append({"dataset": f"same source {url}", "papers": sorted({p for p, _ in lst}),
                           "cites": [f"[sources.csv · {f}]" for _, f in sorted(lst)]})

    # ---- shared authors (same group)
    auth = {pid: _authors(docs[pid]) for pid in pids if docs.get(pid) is not None}
    groups = []
    for i, a in enumerate(pids):
        for b in pids[i + 1:]:
            common = sorted(auth.get(a, set()) & auth.get(b, set()))
            if len(common) >= 2:
                groups.append({"papers": [a, b], "authors": common[:8]})

    # ---- findings of different papers on the same topic, every pair, most similar first
    tops = {d["paper_id"]: _topics(d, docs.get(d["paper_id"])) for d in dossiers}
    pairs = []
    for i, a in enumerate(pids):
        for b in pids[i + 1:]:
            for topic in set(tops[a]) & set(tops[b]):
                best = None
                for fa in tops[a][topic]:
                    for fb in tops[b][topic]:
                        ov = len(_content(fa["finding"]) & _content(fb["finding"]) - {topic.lower()})
                        if best is None or ov > best[0]:
                            best = (ov, fa, fb)
                if best:
                    pairs.append({"topic": topic, "overlap": best[0], "a": {"paper": a, **best[1]},
                                  "b": {"paper": b, **best[2]}})
    pairs.sort(key=lambda p: -p["overlap"])
    shared_sets = [set(x["papers"]) for x in shared]
    compared = []
    for k, p in enumerate(pairs):
        a, b = p["a"]["paper"], p["b"]["paper"]
        rel, why = "same topic, not compared", ""
        if llm and k < 15:
            try:
                r = llm.complete_json(CONFLICT_SYSTEM, f"Entity: {p['topic']}\nPaper A ({a}): {p['a']['finding']}\n"
                                                       f"Paper B ({b}): {p['b']['finding']}", max_tokens=300)
                rel, why = str(r.get("relation", "unrelated")).lower(), str(r.get("why", ""))
            except Exception as e:
                warn(f"conflict check: {e}")
        elif p["overlap"] >= 2:
            da, db = _direction(p["a"]["finding"]), _direction(p["b"]["finding"])
            if da and db and da != db:
                rel, why = "possible conflict", "opposite directions for the same entity and outcome words"
        if any({a, b} <= s for s in shared_sets) and rel not in ("unrelated",):
            why = (why + " " if why else "") + "Both papers use the same data, so they are not independent confirmations."
        compared.append({"topic": p["topic"], "relation": rel, "why": why, "a": p["a"], "b": p["b"]})

    # ---- not independent: same cohort / dataset behind two papers
    non_indep = [{"dataset": x["dataset"], "papers": x["papers"], "cites": x["cites"]} for x in shared]

    # ---- further evidence needed
    needed = []
    for d in dossiers:  # in the status words of the dossiers: CONTRADICTED first, then CANNOT BE ASSESSED
        st = {c["n"]: _claim_status(c) for c in d["claims"]}
        contra = [c for c in d["claims"] if st[c["n"]] == "CONTRADICTED"]
        partial = [c for c in d["claims"] if st[c["n"]] == "CANNOT BE ASSESSED"
                   and str(c.get("status_detail") or "").startswith("verified in part")]
        cannot = [c for c in d["claims"] if st[c["n"]] == "CANNOT BE ASSESSED" and c not in partial]
        # at most 4 of each kind; the rest is counted, never dropped without a word
        items = [f"claim {c['n']} CONTRADICTED" + (f" ({c['status_detail']})" if c.get("status_detail") else "")
                 + f": {_cut(c['claim'], 100)} {(c.get('stated_at') or [''])[0]}".rstrip() for c in contra[:4]]
        items += _more(len(contra), 4, "CONTRADICTED")
        items += [f"claim {c['n']} CANNOT BE ASSESSED"
                  + (f" (supported by claim{'s' if len(c['supported_by']) > 1 else ''} "
                     f"{', '.join(map(str, c['supported_by']))})" if c.get("supported_by") else "")
                  + f": {_cut(c['claim'], 100)}" for c in cannot[:4]]
        items += _more(len(cannot), 4, "CANNOT BE ASSESSED")
        # a claim that a published correction lowered is evidence to see again, not a passing partial check
        corr = [c for c in partial if "published correction" in (c.get("status_detail") or "")]
        items += [f"claim {c['n']} CANNOT BE ASSESSED ({c['status_detail']}): {_cut(c['claim'], 100)} "
                  f"{(c.get('stated_at') or [''])[0]}".rstrip() for c in corr[:4]]
        items += _more(len(corr), 4, "CANNOT BE ASSESSED after a published correction")
        unread = d["data_and_code_check"]["could_not_run"]
        avail = [_cut(m["text"], 160) for m in d["reporting_gaps"]["missing_information"]
                 if m.get("kind") == "availability"]
        needed.append({"paper": d["paper_id"], "contradicted": len(contra), "cannot_assess": len(cannot),
                       "partially_supported": len(partial), "items": items,
                       "unavailable": [u["file"] for u in unread][:5], "access": avail[:3]})

    # ---- claims by status (the hackathon's words), per paper and in total
    by_status = {d["paper_id"]: status_counts(d) for d in dossiers}
    total = {s: sum(c[s] for c in by_status.values()) for s in STATUSES}

    return {"papers": pids, "shared_data": shared, "not_independent": non_indep, "shared_authors": groups,
            "findings_compared": compared, "further_evidence_needed": needed,
            "status_counts": {"total": total, "by_paper": by_status},
            "recommendations": {d["paper_id"]: d["recommendation"]["decision"] for d in dossiers},
            "look_first": look_first(dossiers)}


_REC_RANK = {"Reject": 0, "Major revision": 1, "Minor revision": 2, "Accept": 3}


def look_first(dossiers: list[dict]) -> list[dict]:
    """The papers in the order a reader should open them, each with the one reason that puts it there: a claim the
    paper's own evidence contradicts first, then a conclusion that does not follow, then the code doing something
    other than the paper says, then what the evidence leaves open."""
    out = []
    for d in dossiers:
        claims = d.get("claims") or []
        contra = [c for c in claims if _claim_status(c) == "CONTRADICTED"]
        ex = d.get("expert") or {}
        follows = (ex.get("conclusion") or {}).get("follows", "")
        majors = ex.get("major") or []
        differ = (d.get("code_vs_methods") or {}).get("differ") or []
        n = len(claims) or 1
        verified = sum(1 for c in claims if _claim_status(c) == "VERIFIED")
        if contra:
            c = contra[0]
            why = f"{len(contra)} claim(s) contradicted by the paper's own evidence, e.g. “{_cut(c['claim'], 110)}”"
            cite = (c.get("stated_at") or [""])[0]
        elif follows == "no" or (follows == "partly" and majors):
            m = majors[0] if majors else ex.get("conclusion") or {}
            why = f"the conclusions follow {'only in part' if follows == 'partly' else 'not'}: {_cut(m.get('text', ''), 140)}"
            cite = m.get("cite", "")
        elif differ:
            why = f"the authors' code does something other than the paper says: {_cut(differ[0].get('what', ''), 140)}"
            cite = differ[0].get("code_cite", "")
        else:
            why = f"{verified} of {len(claims)} main claims verified; nothing contradicted"
            cite = ""
        score = (len(contra) * 100 + (40 if follows == "no" else 15 if follows == "partly" else 0) + len(majors) * 5
                 + len(differ) * 8 + (1 - verified / n) * 10)
        out.append({"paper": d["paper_id"], "why": why, "cite": cite, "score": round(score, 1),
                    "recommendation": (d.get("recommendation") or {}).get("decision", "")})
    out.sort(key=lambda x: (-x["score"], _REC_RANK.get(x["recommendation"], 9)))
    return out


def _more(total: int, shown: int, what: str) -> list[str]:
    """"… and 2 more CANNOT BE ASSESSED" when a list stops before its end."""
    return [f"… and {total - shown} more {what}"] if total > shown else []


def _cut(text: str, limit: int) -> str:
    """At most `limit` characters, cut after a whole sentence (never mid-word): the first sentence alone, cut at a
    word with "…", when even it is longer than the limit."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    out = ""
    for s in re.split(r"(?<=[.!?])\s+", text):
        if len(out) + len(s) + (1 if out else 0) > limit:
            break
        out = (out + " " + s) if out else s
    if out:
        return out
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


STATUSES = ("VERIFIED", "CONTRADICTED", "CANNOT BE ASSESSED")  # the hackathon's three labels
_STATUS_OF = {"Supported": "VERIFIED", "Partially supported": "CANNOT BE ASSESSED",
              "Not supported": "CONTRADICTED", "Cannot be assessed": "CANNOT BE ASSESSED"}


def _claim_status(c: dict) -> str:
    """A claim's status; from its verdict for an older dossier that carries none."""
    s = c.get("status") or _STATUS_OF.get(c.get("verdict", ""), "CANNOT BE ASSESSED")
    return s if s in STATUSES else "CANNOT BE ASSESSED"


def status_counts(d: dict) -> dict[str, int]:
    """Claims of one dossier by status; from each claim's "status" (or its verdict, for an older dossier)."""
    out = {s: 0 for s in STATUSES}
    for c in d.get("claims", []):
        out[_claim_status(c)] += 1
    return out


def collection_markdown(s: dict) -> str:
    L = ["# Collection summary", "", f"Papers reviewed: {len(s['papers'])}", ""]
    if s.get("look_first"):
        L += ["## Where to look first", ""]
        L += [f"{i}. **{x['paper']}** ({x['recommendation']}): {x['why']} {x['cite']}".rstrip()
              for i, x in enumerate(s["look_first"], 1)]
        L.append("")
    sc = s.get("status_counts")
    if sc and sc.get("by_paper"):
        L += ["## Claims by status", "", "| Paper | " + " | ".join(STATUSES) + " | Recommendation |",
              "|---|" + "---|" * (len(STATUSES) + 1)]
        for p, c in sc["by_paper"].items():
            L.append(f"| {p} | " + " | ".join(str(c.get(x, 0)) for x in STATUSES) +
                     f" | {s.get('recommendations', {}).get(p, '')} |")
        L.append("| **Total** | " + " | ".join(f"**{sc['total'].get(x, 0)}**" for x in STATUSES) + " | |")
        L.append("")
    L += ["## Conflicting findings", ""]
    real = [c for c in s["findings_compared"] if "conflict" in c["relation"]]
    if real:
        for c in real:
            L.append(f"- **{c['topic']}** ({c['relation']}): {c['why']}")
            L.append(f"  - {c['a']['paper']}: {c['a']['finding']} {c['a']['cite']}")
            L.append(f"  - {c['b']['paper']}: {c['b']['finding']} {c['b']['cite']}")
    else:
        L.append("- No direct conflict found between the papers' findings.")
    other = [c for c in s["findings_compared"] if "conflict" not in c["relation"] and c["relation"] != "unrelated"]
    compared = [c for c in other if c["relation"] != "same topic, not compared"]
    uncompared = [c for c in other if c["relation"] == "same topic, not compared"]
    if compared:
        L += ["", "Findings on shared topics, compared and not in conflict:", ""]
        for c in compared[:6]:
            L.append(f"- {c['topic']}: {c['a']['paper']} {c['a']['cite']} vs {c['b']['paper']} {c['b']['cite']} — "
                     f"{c['relation']}{': ' + c['why'] if c['why'] else ''}")
    if uncompared:
        L += ["", "Findings on the same topic, not compared:", ""]
        for c in uncompared[:6]:
            L.append(f"- {c['topic']}: {c['a']['paper']} {c['a']['cite']} vs {c['b']['paper']} {c['b']['cite']}"
                     + (f" — {c['why']}" if c["why"] else ""))
    L += ["", "## Studies that share data", ""]
    L += [f"- {x['dataset']}: {', '.join(x['papers'])} {' '.join(x['cites'])}" for x in s["shared_data"]] or \
         ["- No dataset, cohort or file is shared between the papers."]
    if s.get("not_independent"):
        L += ["", "Findings that rest on the same data are not independent confirmations of each other: "
                  + "; ".join(f"{', '.join(x['papers'])} ({x['dataset']})" for x in s["not_independent"]) + "."]
    if s["shared_authors"]:
        L += ["", "Shared research groups (context, not a conflict):", ""]
        L += [f"- {', '.join(g['papers'])}: {', '.join(g['authors'])}" for g in s["shared_authors"]]
    L += ["", "## Further evidence needed", ""]
    for n in s["further_evidence_needed"]:
        L.append(f"- **{n['paper']}**: {n.get('contradicted', 0)} CONTRADICTED, {n['cannot_assess']} CANNOT BE ASSESSED"
                 + (f" ({n['partially_supported']} of them verified in part)" if n['partially_supported'] else ""))
        for it in n["items"]:
            L.append(f"  - {it}")
        if n["unavailable"]:
            L.append(f"  - not available or not runnable: {', '.join(n['unavailable'])}")
        for acc in n.get("access", []):
            L.append(f"  - data access: {acc}")
    L += ["", "## Recommendations", ""]
    L += [f"- {p}: {r}" for p, r in s["recommendations"].items()]
    return "\n".join(L) + "\n"
