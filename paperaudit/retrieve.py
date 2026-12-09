"""Find candidate evidence for a claim inside the paper.

Hybrid scoring, no external services needed:
  * BM25 over every body sentence, caption and table row
  * exact-number matching (a claim of "23.4%" should land on the sentence or
    table row that contains 23.4)
  * section prior (results / tables / captions are where findings live)
  * the claim's own sentence is excluded: a claim cannot be its own evidence
Optionally re-ranks with a sentence-embedding model when one is available.
"""

from __future__ import annotations

import math
import re
from collections import Counter

from .model import Claim, ClaimType, Document, Kind, Sentence

_STOP = set("""a an the of in on at to for from by with and or not no is are was were be been being this that
these those it its as than then there their our we they he she which who whom whose what when where why how
can could may might will would shall should do does did have has had into over under between among also such
using use used based both each other more most less least very significant significantly study studies paper
results result show shows showed shown found find finding findings""".split())

# never the digits of an identifier such as "3A4" or "83A4" (OCR of βA4): a number followed by letter-and-digit
_NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:,\d{3})*(?:[.,]\d+)?(?![\d.,]*[A-Za-z]\d)(?:\s?%)?")


def tokens(text: str) -> list[str]:
    toks = re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", text.lower())
    return [stem(t) for t in toks if t not in _STOP and len(t) > 1]


def stem(t: str) -> str:
    for suf in ("ations", "ation", "ings", "ing", "ies", "ied", "ness", "ment", "ally", "ed", "es", "ly", "s"):
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            return t[: -len(suf)]
    return t


def numbers(text: str) -> set[str]:
    out = set()
    text = re.sub(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", " ", text)  # citation markers are not data
    for m in _NUM.finditer(text):
        v = m.group(0).replace("−", "-").replace(" ", "").rstrip("%")
        v = re.sub(r",(?=\d{3}(?!\d))", "", v).replace(",", ".")  # 7,000 -> 7000 ; 0,5 -> 0.5
        try:
            f = float(v)
        except ValueError:
            continue
        if f in (0, 1, 2) and "." not in v:  # too common to be informative
            continue
        if 1900 <= f <= 2100 and "." not in v:  # years
            continue
        out.add(str(f).rstrip("0").rstrip("."))
    return out


class Index:
    def __init__(self, doc: Document, k1: float = 1.4, b: float = 0.75):
        self.doc = doc
        self.units: list[Sentence] = [s for s in doc.body()]
        self.toks = [tokens(s.text) for s in self.units]
        self.nums = [numbers(s.text) for s in self.units]
        self.df: Counter[str] = Counter()
        for t in self.toks:
            self.df.update(set(t))
        self.N = len(self.units)
        self.avgdl = sum(map(len, self.toks)) / max(1, self.N)
        self.k1, self.b = k1, b
        self._emb = None

    def bm25(self, q: list[str], i: int) -> float:
        tf = Counter(self.toks[i])
        dl = len(self.toks[i])
        score = 0.0
        for t in set(q):
            if t not in tf:
                continue
            idf = math.log(1 + (self.N - self.df[t] + 0.5) / (self.df[t] + 0.5))
            score += idf * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return score

    def search(self, claim: Claim, k: int = 8) -> list[tuple[Sentence, float]]:
        q = tokens(claim.text)
        qn = numbers(claim.text)
        own = set(claim.source_ids)
        scored = []
        for i, s in enumerate(self.units):
            if s.id in own or s.section in SUMMARY_SECTIONS:
                continue  # a claim is not its own evidence, nor is the paper's summary of itself
            score = self.bm25(q, i)
            if qn:
                shared = len(qn & self.nums[i])
                score += 3.0 * shared
            score *= section_prior(claim, s)
            if score > 0:
                scored.append((s, score))
        scored.sort(key=lambda x: -x[1])
        if self._emb is not None and scored:
            scored = self._rerank(claim, scored[: k * 4])
        return scored[:k]

    # ---------------------------------------------------------- optional dense re-rank
    def enable_embeddings(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> bool:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            return False
        self._emb = SentenceTransformer(model_name)
        self._vecs = self._emb.encode([s.text for s in self.units], normalize_embeddings=True,
                                      show_progress_bar=False)
        self._pos = {s.id: i for i, s in enumerate(self.units)}
        return True

    def _rerank(self, claim: Claim, cands):
        qv = self._emb.encode([claim.text], normalize_embeddings=True, show_progress_bar=False)[0]
        top = max(c[1] for c in cands) or 1.0
        out = []
        for s, sc in cands:
            dense = float(self._vecs[self._pos[s.id]] @ qv)
            out.append((s, 0.5 * sc / top + 0.5 * max(dense, 0)))
        out.sort(key=lambda x: -x[1])
        return out


SUMMARY_SECTIONS = ("abstract", "conclusion", "front matter")
PRIMARY_SECTIONS = ("results", "body")  # "body": journals without section headings (Science, Nature letters)


def section_prior(claim: Claim, s: Sentence) -> float:
    sec = s.section
    w = 1.0
    if s.kind in (Kind.TABLE, Kind.CAPTION):
        w *= 1.4
    if claim.type in (ClaimType.RESULT, ClaimType.COMPARISON, ClaimType.CAUSAL, ClaimType.INTERPRETATION):
        if sec == "results":
            w *= 1.5
        elif sec == "body":
            w *= 1.3
        elif sec == "introduction":
            w *= 0.6
    elif claim.type == ClaimType.METHOD:
        if sec == "methods":
            w *= 1.6
    return w
