"""The expert assessment: a senior reviewer's critique of the paper, held to the same rule as everything else.

The strongest model of the run (the referee, Claude Opus 5.5 by default) reads the whole paper, with every sentence
numbered, and the findings of the checks (statuses, recomputed statistics, method concerns). It writes what a senior
referee would: an overall assessment, whether the conclusions follow from the evidence, the major and minor concerns
and the strengths. Every point must quote words copied from one numbered sentence of the paper. Before anything
reaches the dossier:

  * the quote must be in that sentence (Unicode- and spacing-insensitive), or the point is dropped;
  * every number of the point must be in the paper or in the findings of the checks, or the point is dropped (a
    number the model made up never reaches the reader);
  * a point about the tool, the retrieved passages or the dossier instead of the paper is dropped.

The assessment never changes a status: those rest on the checks. citecheck re-opens its quotes like any other.
"""

from __future__ import annotations

import os
import re
import threading

from .citecheck import norm
from .llm import ModelRefused, warn
from .model import Document, Kind

SENIOR_SYSTEM = """You are the senior reviewer of a scientific paper for a journal. Automated checks have already
labelled each main claim (VERIFIED / CONTRADICTED / CANNOT BE ASSESSED) and recomputed what the paper's numbers allow;
those results are given to you and are final: do not re-label claims and do not report arithmetic or statistical
errors other than the ones the checks list.

Your job is the judgment a careful expert adds: does the design answer the question, are there confounders, missing
controls, selection or measurement problems, a sample too small for the claim, analyses that do not fit the data,
conclusions or causal language that go beyond what was shown, results that need replication, and what the paper does
well. Be specific to this paper: name the experiment, group, measure or figure. No generic advice, nothing about
formatting, typos, references or the automated checks themselves. Say only what the paper supports; when something
is a question rather than a flaw, say so.

Every point must rest on one numbered sentence of the paper: give its id ("p3.s12") and a quote of 6 to 30 words
copied exactly, character for character, from that sentence. Use a number only if it is written in the paper or in
the check results.

Answer with JSON only:
{"overall": "3 to 4 sentences: what the paper shows, how strong the evidence is, the main reservation",
 "conclusion": {"follows": "yes|partly|no", "text": "one or two sentences", "sid": "p..", "quote": "..."},
 "major": [{"text": "...", "sid": "p..", "quote": "..."}],
 "minor": [{"text": "...", "sid": "p..", "quote": "..."}],
 "strengths": [{"text": "...", "sid": "p..", "quote": "..."}]}
"follows": "yes" when the main conclusions are supported by what the paper shows, even with caveats; "partly" when
at least one main conclusion goes clearly beyond the evidence; "no" when the main conclusion is not supported.
A major concern is a flaw that, left as it is, makes a main conclusion unreliable (a confounder or bias that could
explain the result, a design that cannot answer the question, a causal claim from data that cannot support it, an
analysis that does not fit the data). Anything that would only make the paper better (more detail, an extra
analysis, a limitation to state, a sample that limits generality) is a minor concern. Many sound papers have no major
concern; never fill the lists to reach their limit.
At most 4 major concerns, 4 minor concerns and 3 strengths; fewer is better than weak ones."""

MAX_CHARS = 160_000  # the paper's numbered text given to the model (about 40k tokens)
_META = re.compile(r"\b(the tool|retriev\w*|dossier|automated check|passages? (?:shown|given|provided))\b", re.I)
_NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:[.,]\d+)*(?:\.\d+)?%?")


def paper_text(doc: Document) -> str:
    out, section = [], None
    for s in doc.sentences:
        if s.kind == Kind.HEADING:
            continue
        if s.section != section:
            section = s.section
            out.append(f"\n## {section}")
        out.append(f"[{s.id}] {s.text}")
    text = "\n".join(out)
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n[... the rest of the paper is cut ...]"


def findings_text(d: dict) -> str:
    L = ["Claims and their status from the checks:"]
    for c in d.get("claims", []):
        L.append(f"- Claim {c['n']} [{c.get('status', '')}; basis: {c.get('basis', '')}]: {c['claim']}"
                 + (f" ({c['status_detail']})" if c.get("status_detail") else ""))
    g = d.get("reporting_gaps", {})
    if g.get("documented_problems"):
        L.append("Documented problems found by the checks:")
        L += [f"- {p['text']}" for p in g["documented_problems"]]
    if g.get("methods_concerns"):
        L.append("Method concerns found by the checks:")
        L += [f"- {m['text']}" for m in g["methods_concerns"]]
    st = d.get("data_and_code_check", {}).get("statistics", [])
    if st:
        L.append("Statistics recomputed:")
        L += [f"- {s.get('what', '')} -> {'consistent' if s.get('consistent') else 'does not match'}" for s in st[:12]]
    files = d.get("data_and_code_check", {}).get("files_read", [])
    if files:
        L.append("Data files read: " + ", ".join(files[:12]))
    return "\n".join(L)


def _numbers(text: str) -> set[str]:
    return {x.replace("−", "-").rstrip("%").replace(",", "") for x in _NUM.findall(text)}


def _ok_numbers(text: str, allowed: set[str]) -> bool:
    for n in _numbers(text):
        bare = n.lstrip("-")
        if len(bare.replace(".", "")) < 2 and "." not in bare:
            continue  # single digits ("two groups", "Figure 3")
        if bare not in allowed and n not in allowed:
            return False
    return True


def _point(p, doc_sents: dict, allowed: set[str], cite) -> dict | None:
    if not isinstance(p, dict):
        return None
    text, sid, quote = str(p.get("text", "")).strip(), str(p.get("sid", "")).strip(), str(p.get("quote", "")).strip()
    quote = quote.strip("“”\"' ")
    s = doc_sents.get(sid)
    if not text or s is None or len(norm(quote)) < 12 or norm(quote) not in norm(s.text):
        return None
    if _META.search(text) or not _ok_numbers(text, allowed):
        return None
    return {"text": text, "quote": quote, "sid": sid, "cite": cite(sid)}


_FB_LOCK = threading.Lock()


def _fallback(llm, model):
    """The model asked when the expert's model refuses: PAPERAUDIT_SENIOR_FALLBACK (Claude Sonnet 5.5 by default),
    created once per run and kept on the main model so its cost is counted."""
    from .llm import AnthropicLLM, Guarded

    inner = getattr(llm, "inner", llm)
    name = os.environ.get("PAPERAUDIT_SENIOR_FALLBACK", "claude-sonnet-5-5").strip()
    if not name or name.lower() == "none" or not isinstance(getattr(model, "inner", model), AnthropicLLM):
        return None
    with _FB_LOCK:
        fb = getattr(inner, "senior_fallback", None)
        if fb is None:
            try:
                fb = Guarded(AnthropicLLM(name))
            except Exception:
                return None
            inner.senior_fallback = fb
    return fb


def senior_review(llm, doc: Document, d: dict, pid: str, paper_rel: str) -> dict | None:
    """The expert assessment of one dossier (d: the finished dossier dict), or None without a model or on failure."""
    from .dossier import cite_sentence

    model = getattr(llm, "referee", None) or llm
    if model is None or not hasattr(model, "complete_json") or not doc.sentences:
        return None
    findings = findings_text(d)
    user = (f"Title: {d.get('title', '')}\n\nCHECK RESULTS\n{findings}\n\nTHE PAPER (every sentence numbered)\n"
            f"{paper_text(doc)}")
    # a refusal of a scientific paper is a false positive: another strong model (Sonnet), then the main model
    r, by = None, model
    chain = [model] + [x for x in (_fallback(llm, model), llm) if x is not None and x is not model]
    for m in chain:
        try:
            r, by = m.complete_json(SENIOR_SYSTEM, user, max_tokens=6000), m
            break
        except Exception as e:
            warn(f"expert assessment by {getattr(m, 'name', '?')} failed for {pid}: {type(e).__name__}: {str(e)[:120]}")
            if not isinstance(e, ModelRefused):
                break
    if not isinstance(r, dict):
        return None
    sents = {s.id: s for s in doc.sentences}
    allowed = _numbers(" ".join(s.text for s in doc.sentences)) | _numbers(findings)
    cite = lambda sid: cite_sentence(pid, doc, sid, paper_rel)  # noqa: E731
    out = {"by": getattr(by, "name", "").replace("anthropic:", "")}
    ov = str(r.get("overall", "")).strip()
    out["overall"] = ov if ov and not _META.search(ov) and _ok_numbers(ov, allowed) else ""
    con = r.get("conclusion") if isinstance(r.get("conclusion"), dict) else {}
    cp = _point(con, sents, allowed, cite)
    if cp and str(con.get("follows", "")).lower() in ("yes", "partly", "no"):
        out["conclusion"] = {**cp, "follows": str(con["follows"]).lower()}
    dropped = 0
    for key, cap in (("major", 4), ("minor", 4), ("strengths", 3)):
        items = r.get(key) if isinstance(r.get(key), list) else []
        kept = [x for x in (_point(p, sents, allowed, cite) for p in items) if x]
        dropped += len(items) - len(kept)
        out[key] = kept[:cap]
    out["dropped"] = dropped
    return out
