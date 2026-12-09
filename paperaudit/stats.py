"""Statistics redone without a language model, from the paper's own text and from its data tables.

From the text (one sentence at a time, only what the sentence writes out in full):
  * test statistic vs P           "Z = 2.44, P = 0.014", "t(28) = 2.1, P = .04", "chi2(1) = 5.2, P = 0.02"
  * two estimates and their SEs   "0.50 ± 0.06 ... 0.16 ± 0.03 (Z = 2.44 ...)": the Z the two estimates imply
  * estimate inside its CI        "1.12 (95% CI, 1.07 to 1.17)"; ratios near the CI's log mid-point
  * k of n and its percentage     "41 of 605 (6.8%)"
From the data (shapes recognised by column names):
  * cases / at-risk by ordered group  -> incidence per group, chi-square, Cochran-Armitage trend test
  * frequency + denominator for two groups -> counts, 2x2 chi-square per category

Every recomputation records what was computed, from where, the result, and a stand-alone Python script that
redoes it (written next to the dossier as reproduction/reproduce_NN.py). An inconsistency is reported as a
documented problem with the arithmetic shown; it never changes a verdict by itself (a major one in the sentence
that states a claim makes that claim's status CONTRADICTED in the dossier). When it does not add up, `direction`
says whether the paper under- or overstates its significance.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from .data import DataBundle, Table, _decimals, to_number
from .model import Document, Kind


@dataclass
class Stat:
    kind: str            # "test-vs-P", "two-estimates", "ci", "k-of-n", "trend", "chi2-2x2"
    what: str            # plain statement
    consistent: bool
    cite: str            # where the inputs are
    reported: str = ""
    recomputed: str = ""
    severity: str = ""   # "" | "minor" | "major"
    script: str = ""
    sid: str = ""        # sentence id when from the text
    rows: list = field(default_factory=list)
    direction: str = ""  # when it does not add up: does the paper over- or understate its significance?
    sign: str = ""       # when it does not add up: is the recomputed statistic "larger" or "smaller" than published?
    note: str = ""       # a checkable observation about the inputs (e.g. the ± values are binomial standard errors)
    term: str = ""       # the row label a data statistic is about ("E4"), to tie it to the claims that name it
    rough: str = ""      # why it is only a rough check (observations not independent: "alleles are not independent")


_UNDER = "the paper understates its significance; the stated difference holds"
_OVER = "the stated significance is overstated"
_NULL_CONTRA = "the paper states no difference, which the recomputed statistic contradicts"
# a sentence (or claim) that states the absence of a difference: a smaller recomputed P contradicts it, never "holds"
NULL_FINDING = re.compile(r"\b(no (?:significant |statistically significant |clear |detectable )?(?:difference|association|"
                          r"effect|change|correlation|relationship)s?|not (?:statistically )?significant(?:ly)?|"
                          r"did not (?:differ|change|vary)|(?:was|were) not (?:associated|correlated|different)|"
                          r"not associated|n\.\s?s\.)", re.I)


def _phi(z: float) -> float:
    return 0.5 * math.erfc(-z / math.sqrt(2))


def _p_from(stat: str, value: float, df: float | None) -> float | None:
    from scipy import stats as st

    s = stat.lower()
    if s in ("z",):
        return 2 * (1 - _phi(abs(value)))
    if s == "t" and df:
        return float(2 * st.t.sf(abs(value), df))
    if s in ("chi2", "χ2", "chi-square", "χ²") and df:
        return float(st.chi2.sf(value, df))
    if s == "f" and df:
        return None
    return None


def _p_tol(p_text: str) -> tuple[str, float]:
    """('<'|'='|'>', value) from 'P = 0.014' / 'P<0.001' / 'P = .04'."""
    m = re.match(r"\s*([<>=≤≥])\s*(0?\.\d+|\d(?:\.\d+)?(?:\s*[×x]\s*10\s*[-−–]\s*\d+)?)", p_text)
    if not m:
        return "", float("nan")
    raw = m.group(2).replace(" ", "")
    if "10" in raw and ("×" in raw or "x" in raw):
        base, exp = re.split(r"[×x]10", raw)
        v = float(base) * 10 ** -float(re.sub(r"[-−–]", "", exp))
    else:
        v = float(raw)
    op = {"≤": "<", "≥": ">"}.get(m.group(1), m.group(1))
    return op, v


_TEST = re.compile(r"\b(?P<stat>[Zzt]|chi2|χ2|χ²|chi-square)\s*(?:\((?P<df>\d+(?:\.\d+)?)\))?\s*=\s*(?P<val>[-−]?\d+(?:\.\d+)?)"
                   r"[,;]?\s*(?:and\s+)?[Pp]\s*(?P<p>[<>=≤≥]\s*(?:0?\.\d+|\d(?:\.\d+)?(?:\s*[×x]\s*10\s*[-−–]\s*\d+)?))")
_PM = re.compile(r"(?<![\d.])(0?\.\d+|\d+(?:\.\d+)?)\s*(?:±|\+/-|\+-| t )\s*(0?\.\d+|\d+(?:\.\d+)?)")
_CI = re.compile(r"(?<![\d.])(\d+\.\d+)\s*(?:\(|;|,)?\s*(?:95%\s*(?:confidence interval|CI)[,:]?\s*)?\(?\s*"
                 r"(\d+\.\d+)\s*(?:to|–|-|−)\s*(\d+\.\d+)\s*\)?", re.I)
_KN = re.compile(r"(?<![\d.])(\d+)\s+(?:of|/|out of)\s+(\d+)\s*(?:[a-z ]{0,40}?)\(\s*(\d+(?:\.\d+)?)\s*%\s*\)", re.I)
_SKIP = re.compile(r"\b(adjusted|one-sided|bonferroni|fdr|bootstrap|exact|permutation|auc|c statistic|bayes|"
                   r"median|interquartile|iqr|range)\b", re.I)


def _script(body: str) -> str:
    return ("# Recomputation written by paperaudit; runs with the Python standard library only.\n"
            "import math\n\n\ndef phi(z):\n    return 0.5 * math.erfc(-z / math.sqrt(2))\n\n\n" + body.strip() + "\n")


def _binomial_note(txt: str, pms, z_text: str = "") -> str:
    """When each "p ± se" of a sentence is the binomial standard error √(p(1−p)/n) of a count the sentence gives
    (n people, or 2n alleles / chromosomes of n people), say so: the Z those numbers imply is then fixed, and a
    published Z that differs cannot come from them. "" when no count of the sentence fits every ± value."""
    raw = _PM.findall(txt)
    if len(raw) != len(pms) or len(raw) < 2:
        return ""
    body = txt.replace(z_text, " ") if z_text else txt
    for a, b in raw:  # the counts: whole numbers of the sentence that are not one of the estimates or the Z
        body = body.replace(f"{a}", " ", 1).replace(f"{b}", " ", 1)
    counts = [int(m) for m in re.findall(r"(?<![\d.])(\d{1,6})(?![\d.])", body) if int(m) >= 5]
    if not counts:
        return ""
    allele = bool(re.search(r"lele|chromosom", txt, re.I))  # "allele", and its OCR misreadings "alele", "aUlele"
    found = []
    for (p_raw, se_raw), (p, se) in zip(raw, pms):
        half = 0.5 * 10 ** -_decimals(se_raw) + 1e-9
        fit = None
        for N in counts:
            for n, doubled in ((N, False), (2 * N, True)):
                if 0 < p < 1 and abs(math.sqrt(p * (1 - p) / n) - se) <= half:
                    fit = (n, N, doubled)
                    break
            if fit:
                break
        if not fit:
            return ""
        found.append(fit)
    ns = " and ".join(str(n) for n, _, _ in found)
    unit = " chromosomes" if allele and all(d for _, _, d in found) else ""
    why = (" (" + " and ".join(f"2 × {N}" for _, N, _ in found) + " people)") if all(d for _, _, d in found) else ""
    return (f"the ± values equal the binomial standard errors √(p(1−p)/n) for n = {ns}{unit}{why}, "
            "so the published Z cannot come from these numbers")


_CASES = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{3})+|\d+)\s+(?:new\s+|incident\s+)?cases\b", re.I)
_TOTAL = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{3})+|\d+)\s+(?:participants|subjects)\b", re.I)
_N_EQ = re.compile(r"\b[nN]\s*=\s*(\d[\d,]*)")
_P_AFTER = re.compile(r"[Pp]\s*([<>=≤≥])\s*(0?\.\d+|\d(?:\.\d+)?)")
_NEG_GROUP = re.compile(r"\b(?:did not|does not|do not|without|non-?cases?|never)\b", re.I)


def _group_sizes(doc: Document) -> tuple[int, int] | None:
    """(cases, everyone) as the paper states them most often ("255 new cases", "2377 participants"), or None."""
    from collections import Counter

    cases, total = Counter(), Counter()
    for s in doc.sentences:
        if s.kind != Kind.TEXT:
            continue
        cases.update(int(m.group(1).replace(",", "")) for m in _CASES.finditer(s.text))
        total.update(int(m.group(1).replace(",", "")) for m in _TOTAL.finditer(s.text))
    if not cases or not total:
        return None
    k, n = cases.most_common(1)[0][0], total.most_common(1)[0][0]
    return (k, n) if 0 < k < n else None


def _two_means(txt: str, doc: Document, sizes) -> tuple | None:
    """Two "mean ± SD" values of one sentence and the P that compares them, with the two group sizes: from the
    sentence ("n = 30") or, for cases against the rest ("in whom diabetes developed ... did not develop"), from the
    numbers of cases and participants the paper states. None when any of it is missing."""
    if not re.search(r"\bmeans?\b", txt, re.I) or not re.search(r"\bSD\b|standard deviation", txt):
        return None
    pms = list(_PM.finditer(txt))
    if len(pms) < 2:
        return None
    a, b = pms[0], pms[1]
    m1, s1, m2, s2 = float(a.group(1)), float(a.group(2)), float(b.group(1)), float(b.group(2))
    if max(m1, m2) <= 1 or s1 <= 0 or s2 <= 0:  # proportions with standard errors: the two-estimates check
        return None
    pm = _P_AFTER.search(txt, b.end())
    if not pm:
        return None
    ns = [int(x.replace(",", "")) for x in _N_EQ.findall(txt)]
    if len(ns) >= 2:
        n1, n2, src = ns[0], ns[1], "n given in the sentence"
    else:
        if not sizes:
            return None
        k, n = sizes
        after, between = txt[b.end():pm.start()], txt[a.end():b.start()]
        if _NEG_GROUP.search(after) and not _NEG_GROUP.search(between):
            n1, n2 = k, n - k
        elif _NEG_GROUP.search(between) and not _NEG_GROUP.search(after):
            n1, n2 = n - k, k
        else:
            return None
        src = f"n taken from the paper: {k} cases of {n} participants"
    return (a, b, m1, s1, m2, s2, n1, n2, src, pm)


def _welch_p(d: float, s1: float, s2: float, n1: int, n2: int) -> tuple[float, float]:
    from scipy import stats as st

    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    se = math.sqrt(v1 + v2)
    t = d / se if se > 0 else float("inf")
    df = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1)) if n1 > 1 and n2 > 1 else 1.0
    return t, float(2 * st.t.sf(abs(t), df))


def text_checks(doc: Document, pid: str, paper_file: str) -> list[Stat]:
    out: list[Stat] = []
    sizes = _group_sizes(doc)
    for s in doc.sentences:
        if s.kind != Kind.TEXT:
            continue
        cite = f"[{pid} · {paper_file} · p. {s.page} · {s.section} · sentence {s.id}]"
        txt = s.text.replace("−", "-")
        # 1) test statistic vs its P
        for m in _TEST.finditer(txt):
            stat, val = m["stat"], float(m["val"].replace("−", "-"))
            df = float(m["df"]) if m["df"] else None
            p = _p_from(stat if stat.lower() != "z" else "z", val, df)
            op, rep = _p_tol(m["p"])
            if p is None or not op:
                continue
            dec = len(m["p"].split(".")[-1]) if "." in m["p"] else 3
            if op == "=":
                ok = abs(p - rep) <= max(0.5 * 10 ** -dec, 0.0005) + 1e-12 or (rep > 0 and 0.8 <= p / rep <= 1.25)
            elif op == "<":
                ok = p < rep * 1.000001
            else:
                ok = p > rep
            direction = ""
            if not ok:  # do the recomputed and the published P fall on different sides of 0.05?
                if op == "=":
                    rep_sig = rep < 0.05
                elif op == "<":
                    rep_sig = True if rep <= 0.05 else None   # "P < 0.1" says nothing about 0.05
                else:
                    rep_sig = False if rep >= 0.05 else None  # "P > 0.01" says nothing about 0.05
                if rep_sig is not None and (p < 0.05) != rep_sig:
                    direction = (f"the recomputed P is above 0.05: {_OVER}" if p >= 0.05 else
                                 f"the recomputed P is below 0.05 and the published one is not: "
                                 f"{_NULL_CONTRA if NULL_FINDING.search(txt) else _UNDER}")
            sign = "" if ok else ("larger" if p > rep else "smaller")  # the recomputed P against the published one
            out.append(Stat("test-vs-P", f"{stat}{'(' + m['df'] + ')' if m['df'] else ''} = {val} gives P = {p:.3g}; "
                            f"the paper writes P {op} {rep:g}" + (f"; {direction}" if direction else ""),
                            ok, cite, m.group(0), f"P = {p:.3g}",
                            "" if ok else ("major" if (op == "=" and (p < rep / 3 or p > rep * 3)) else "minor"),
                            _script(f"z = {val}\n" + (f"print('two-sided P from z:', 2 * (1 - phi(abs(z))))"
                                                      if stat.lower() == "z" else
                                                      f"from scipy import stats\nprint(stats.{'t' if stat == 't' else 'chi2'}"
                                                      f".sf(abs(z) if '{stat}' == 't' else z, {df}) * {2 if stat == 't' else 1})")),
                            s.id, direction=direction, sign=sign))
        # 2) two estimates with their SE and a reported Z: the Z the estimates imply
        pms = [(float(a), float(b)) for a, b in _PM.findall(txt)]
        zm = re.search(r"\b[Zz]\s*=\s*([-]?\d+(?:\.\d+)?)", txt)
        if len(pms) == 2 and zm and all(0 < b < 1 and 0 <= a <= 1 for a, b in pms):
            (p1, se1), (p2, se2) = pms
            z = (p1 - p2) / math.sqrt(se1 ** 2 + se2 ** 2)
            zr = float(zm.group(1))
            # what rounding of the four inputs allows
            lo = (abs(p1 - p2) - 0.01) / math.sqrt((se1 + 0.005) ** 2 + (se2 + 0.005) ** 2)
            hi = (abs(p1 - p2) + 0.01) / math.sqrt(max(1e-9, (se1 - 0.005) ** 2 + (se2 - 0.005) ** 2))
            ok = lo - 0.05 <= abs(zr) <= hi + 0.05
            direction = ""
            if not ok and lo > abs(zr):  # even the low end of the rounding range is larger
                direction = (f"the recomputed Z is larger than reported: "
                             f"{_NULL_CONTRA if NULL_FINDING.search(txt) else _UNDER}")
            elif not ok and hi < abs(zr):
                direction = f"the recomputed Z is smaller than reported: {_OVER}"
            sign = "" if ok else ("larger" if abs(z) > abs(zr) else "smaller")
            note = "" if ok else _binomial_note(txt, pms, zm.group(0))
            out.append(Stat("two-estimates", f"({p1} - {p2}) / sqrt({se1}² + {se2}²) = {z:.2f} (between {lo:.2f} and "
                            f"{hi:.2f} once the inputs' rounding is allowed for); the paper writes Z = {zr}"
                            + (f"; {direction}" if direction else ""),
                            ok, cite, f"Z = {zr}", f"Z = {z:.2f}", "" if ok else "major",
                            _script(f"p1, se1 = {p1}, {se1}\np2, se2 = {p2}, {se2}\nz = (p1 - p2) / math.sqrt(se1**2 + se2**2)\n"
                                    f"print('Z implied by the two estimates:', round(z, 2), ' two-sided P:', "
                                    f"2 * (1 - phi(abs(z))))\nprint('Z reported in the paper: {zr}')"), s.id,
                            direction=direction, sign=sign, note=note))
        # 2b) two means ± SD and the P that compares them: the two-sample t they imply (a rough check: the paper's
        # own model may adjust or account for related persons)
        tm = _two_means(txt, doc, sizes)
        if tm:
            a, b, m1, s1, m2, s2, n1, n2, src, pm = tm
            op, rep = {"≤": "<", "≥": ">"}.get(pm.group(1), pm.group(1)), float(pm.group(2))
            hm = 0.5 * 10 ** -max(_decimals(a.group(1)), _decimals(b.group(1)))
            hs1, hs2 = 0.5 * 10 ** -_decimals(a.group(2)), 0.5 * 10 ** -_decimals(b.group(2))
            d = abs(m1 - m2)
            t, p = _welch_p(d, s1, s2, n1, n2)
            _, p_lo = _welch_p(d + 2 * hm, max(1e-9, s1 - hs1), max(1e-9, s2 - hs2), n1, n2)  # smallest P
            _, p_hi = _welch_p(max(0.0, d - 2 * hm), s1 + hs1, s2 + hs2, n1, n2)               # largest P
            dec = len(pm.group(2).split(".")[-1]) if "." in pm.group(2) else 0
            if op == "<":
                ok = p_lo < rep
            elif op == ">":
                ok = p_hi > rep
            else:
                half = 0.5 * 10 ** -dec
                ok = p_lo <= rep + half and p_hi >= rep - half
            out.append(Stat(
                "two-means", f"{m1} ± {s1} vs {m2} ± {s2} with n = {n1} and {n2} ({src}): two-sample t = {t:.2f}, "
                f"P = {p:.2g} (between {p_lo:.2g} and {p_hi:.2g} once the inputs' rounding is allowed for); "
                f"the paper writes P {op} {rep:g}", ok, cite, f"P {op} {rep:g}", f"P = {p:.2g}",
                "" if ok else "minor",
                _script(f"m1, s1, n1 = {m1}, {s1}, {n1}\nm2, s2, n2 = {m2}, {s2}, {n2}   # {src}\n"
                        "v1, v2 = s1**2 / n1, s2**2 / n2\nt = (m1 - m2) / math.sqrt(v1 + v2)\n"
                        "df = (v1 + v2)**2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))   # Welch\n"
                        "try:\n    from scipy.stats import t as tdist\n"
                        "    p, how = 2 * tdist.sf(abs(t), df), f'Welch t, df = {df:.0f}'\n"
                        "except ImportError:  # standard library only: the normal approximation, a little smaller\n"
                        "    p, how = 2 * (1 - phi(abs(t))), 'normal approximation (scipy not installed)'\n"
                        "print('two-sample t =', round(t, 2), ' two-sided P =', f'{p:.2g}', f'({how})')\n"
                        f"print('P reported in the paper: {op} {rep:g}')"), s.id))
        # 3) estimate inside its confidence interval (holds whatever the model or adjustment)
        for m in _CI.finditer(txt):
            est, lo, hi = float(m.group(1)), float(m.group(2)), float(m.group(3))
            if not (lo < hi) or not re.search(r"\b(?:CI|confidence interval)\b", txt, re.I):
                continue
            inside = lo <= est <= hi
            ratio = re.search(r"\b(odds ratio|hazard ratio|relative risk|risk ratio|OR|HR|RR)\b", txt) and lo > 0
            note, ok = "", inside
            if inside and ratio:
                mid = math.exp((math.log(lo) + math.log(hi)) / 2)
                dec = _decimals(m.group(1))
                ok = abs(mid - est) <= 0.5 * 10 ** -dec + 0.5 * 10 ** -_decimals(m.group(2)) + 0.01 * est
                note = f"; its log mid-point is {mid:.3f}"
            out.append(Stat("ci", f"{est} with CI {lo} to {hi}{note}", ok, cite, m.group(0), "",
                            "" if ok else ("major" if not inside else "minor"), "", s.id))
        # 4) k of n (x%)
        for m in ([] if _SKIP.search(txt) else _KN.finditer(txt)):
            k, n, pc = int(m.group(1)), int(m.group(2)), float(m.group(3))
            if n == 0 or k > n:
                continue
            exp = 100 * k / n
            dec = _decimals(m.group(3))
            ok = abs(exp - pc) <= 0.5 * 10 ** -dec + 0.05
            out.append(Stat("k-of-n", f"{k}/{n} = {exp:.2f}% vs {pc}% written", ok, cite, m.group(0), f"{exp:.2f}%",
                            "" if ok else ("major" if abs(exp - pc) > 2 else "minor"), "", s.id))
        # 5) "a majority of tumors (64%, 68%, and 50%, respectively)": a majority is more than half
        for m in _MAJORITY.finditer(txt):
            pcs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", m.group("pcs"))]
            low = [p for p in pcs if p <= 50]
            if pcs and low:
                out.append(Stat("majority", f"'a majority' is said of {', '.join(f'{p:g}%' for p in pcs)}; "
                                            f"{', '.join(f'{p:g}%' for p in low)} is not more than half", False, cite,
                                m.group(0), "", "minor", "", s.id))
    out += table_percent_checks(doc, pid, paper_file)
    return out


_MAJORITY = re.compile(r"\b(?:a|the) majority of [a-z -]{2,40}?\((?P<pcs>\s*\d+(?:\.\d+)?\s*%(?:\s*,\s*(?:and\s+)?"
                       r"\d+(?:\.\d+)?\s*%)*)", re.I)
_COUNT_PCT = re.compile(r"(?<![\d.])(\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*\)")


def table_percent_checks(doc: Document, pid: str, paper_file: str) -> list[Stat]:
    """Table rows printed as "n (%)": the cells of one column group share a denominator, so each count over its
    percentage gives the same total. One cell whose total is far from that of its two or more companions is a
    percentage that does not belong to its count ("17 (80.0)" where 17 is 0.8% of 2119)."""
    out: list[Stat] = []
    for s in doc.sentences:
        if s.kind != Kind.TABLE and not s.text.startswith("Table row"):
            continue
        row = s.text.split(":", 1)[-1] if s.text.startswith("Table row") else s.text
        cells = [(int(m.group(1)), float(m.group(2)), m.group(0)) for m in _COUNT_PCT.finditer(row.replace("−", "-"))]
        cells = [c for c in cells if 0 < c[1] <= 100]
        flagged = set()
        for stride in (1, 2, 3):
            for off in range(stride):
                grp = cells[off::stride]
                if len(grp) < 3:
                    continue
                tot = [k * 100 / p for k, p, _ in grp]
                for i, (k, p, shown) in enumerate(grp):
                    rest = [t for j, t in enumerate(tot) if j != i]
                    med = sorted(rest)[len(rest) // 2]
                    if med < 20 or any(abs(t / med - 1) > 0.03 for t in rest):  # companions must agree
                        continue
                    if abs(tot[i] / med - 1) > 0.5 and shown not in flagged:
                        flagged.add(shown)
                        should = 100 * k / med
                        out.append(Stat("table-percent", f"{shown}: {k} is {should:.1f}% of the column's {med:.0f}, "
                                                         f"not {p:g}%", False,
                                        f"[{pid} · {paper_file} · p. {s.page} · {s.section} · sentence {s.id}]",
                                        f"{p:g}%", f"{should:.1f}%", "minor", "", s.id))
    return out


# ----------------------------------------------------------------- data shapes

def _col(t: Table, *pats: str) -> int | None:
    for j, h in enumerate(t.header):
        if all(re.search(p, h, re.I) for p in pats):
            return j
    return None


def _wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def data_checks(b: DataBundle, pid: str) -> list[Stat]:
    from scipy import stats as st

    out: list[Stat] = []
    for t in b.tables:
        if len(t.rows) > 50:
            continue
        # cases / at-risk by group
        kc = _col(t, r"case|event|incident|death|respon|positive")
        nc = _col(t, r"at_?risk|participants|subjects|total|^n$|_n$|patients|people")
        if kc is not None and nc is not None and kc != nc and len(t.rows) >= 2:
            ks = [to_number(r[kc]) for r in t.rows]
            ns = [to_number(r[nc]) for r in t.rows]
            # counts only: a rate column ("response_rate" 0.52) is not a number of cases, and a group with no
            # case or no non-case at all leaves the chi-square undefined
            if (all(x is not None and float(x).is_integer() for x in ks + ns)
                    and all(n > 0 and 0 <= k <= n for k, n in zip(ks, ns))
                    and 0 < sum(ks) < sum(ns)):
                ks, ns = [int(k) for k in ks], [int(n) for n in ns]
                table = [[k, n - k] for k, n in zip(ks, ns)]
                chi2, p, dof, _ = st.chi2_contingency(table, correction=False)
                inc = ", ".join(f"{k}/{n} = {100 * k / n:.1f}% (95% CI {100 * _wilson(k, n)[0]:.1f}–{100 * _wilson(k, n)[1]:.1f})"
                                for k, n in zip(ks, ns))
                lines = [f"{inc}; chi-square({dof}) = {chi2:.2f}, P = {p:.2g}"]
                trend = ""
                if len(ks) >= 3:
                    w = list(range(len(ks)))
                    N, K = sum(ns), sum(ks)
                    pbar = K / N
                    T = sum(wi * (k - n * pbar) for wi, k, n in zip(w, ks, ns))
                    var = pbar * (1 - pbar) * (sum(n * wi * wi for wi, n in zip(w, ns)) - sum(n * wi for wi, n in zip(w, ns)) ** 2 / N)
                    if var > 0:
                        zt = T / math.sqrt(var)
                        pt = 2 * (1 - _phi(abs(zt)))
                        trend = f"; Cochran-Armitage trend z = {zt:.2f}, P = {pt:.2g}"
                where = f"{t.id}, columns '{t.header[kc]}' / '{t.header[nc]}', rows {t.row_numbers[0]}-{t.row_numbers[-1]}"
                script = _script(
                    f"# {t.id}: '{t.header[kc]}' out of '{t.header[nc]}', one row per group (in file order)\n"
                    f"cases = {ks}\nat_risk = {ns}\n"
                    "for k, n in zip(cases, at_risk):\n    print(f'{k}/{n} = {100*k/n:.1f}%')\n"
                    "N, K = sum(at_risk), sum(cases)\np = K / N\n"
                    "chi2 = sum((k - n*p)**2 / (n*p) + ((n-k) - n*(1-p))**2 / (n*(1-p)) for k, n in zip(cases, at_risk))\n"
                    "print('chi-square:', round(chi2, 2), 'df', len(cases) - 1)\n"
                    "w = range(len(cases))\n"
                    "T = sum(wi*(k - n*p) for wi, k, n in zip(w, cases, at_risk))\n"
                    "V = p*(1-p)*(sum(n*wi*wi for wi, n in zip(w, at_risk)) - sum(n*wi for wi, n in zip(w, at_risk))**2 / N)\n"
                    "z = T / math.sqrt(V)\nprint('Cochran-Armitage trend z =', round(z, 2), ' P =', 2*(1-phi(abs(z))))")
                out.append(Stat("trend", lines[0] + trend, True, f"[{pid} · {where}]", "", lines[0] + trend, "", script))
        # frequency + denominator for two groups -> 2x2 per category
        fcols = [j for j, h in enumerate(t.header) if re.search(r"freq", h, re.I)]
        pairs = []
        for j in fcols:
            stem = re.sub(r"_?(allele_)?freq(uency)?$", "", t.header[j], flags=re.I)
            d = next((k for k, h in enumerate(t.header) if k != j and h.startswith(stem) and
                      re.search(r"chromosomes|_n$|total|count|people|subjects|alleles", h, re.I)), None)
            if d is not None:
                pairs.append((stem, j, d))
        if len(pairs) >= 2:
            (sa, fa, da), (sb, fb, db) = pairs[0], pairs[1]
            alloc = {fa: _allocate(t, fa, da), fb: _allocate(t, fb, db)}
            # two alleles (chromosomes) per person: the counts are not independent observations
            allele = any(re.search(r"chromosom|allel", t.header[j], re.I) for j in (da, db))
            for i, r in enumerate(t.rows):
                f1, n1, f2, n2 = (to_number(r[fa]), to_number(r[da]), to_number(r[fb]), to_number(r[db]))
                if None in (f1, n1, f2, n2) or not (0 < f1 < 1 and 0 < f2 < 1):
                    continue
                k1 = alloc[fa][i] if alloc[fa] else round(f1 * n1)
                k2 = alloc[fb][i] if alloc[fb] else round(f2 * n2)
                n1, n2 = int(n1), int(n2)
                if not 0 < k1 + k2 < n1 + n2:  # a column of zeros: no chi-square
                    continue
                chi2, p, _, _ = st.chi2_contingency([[k1, n1 - k1], [k2, n2 - k2]], correction=False)
                orr = (k1 * (n2 - k2)) / max(1, (n1 - k1) * k2)
                label = t.row_label(i) or f"row {t.row_numbers[i]}"
                where = f"{t.id}, row {t.row_numbers[i]} ({label}), columns '{t.header[fa]}', '{t.header[da]}', '{t.header[fb]}', '{t.header[db]}'"
                script = _script(
                    f"# {t.id}, row {t.row_numbers[i]} ({label}): frequency x denominator -> counts (each column's\n"
                    "# counts are shared out so that they add up to its denominator, every one within the rounding of\n"
                    "# its written frequency)\n"
                    f"k1, n1 = {k1}, {n1}   # {sa}: {f1} x {n1} = {f1 * n1:.2f}\n"
                    f"k2, n2 = {k2}, {n2}   # {sb}: {f2} x {n2} = {f2 * n2:.2f}\n"
                    "a, b, c, d = k1, n1 - k1, k2, n2 - k2\nN = a + b + c + d\n"
                    "chi2 = N * (a*d - b*c)**2 / ((a+b)*(c+d)*(a+c)*(b+d))\n"
                    "print(f'{k1}/{n1} vs {k2}/{n2}: chi-square(1) =', round(chi2, 2), ' P =', 2*(1-phi(math.sqrt(chi2))))\n"
                    "print('odds ratio:', round(a*d/(b*c), 2))")
                out.append(Stat("chi2-2x2", f"{label}: {k1}/{n1} ({sa}) vs {k2}/{n2} ({sb}): chi-square(1) = {chi2:.2f}, "
                                f"P = {p:.2g}, odds ratio {orr:.2f}", True, f"[{pid} · {where}]", "",
                                f"chi2 = {chi2:.2f}, P = {p:.2g}", "", script, term=t.row_label(i),
                                rough="alleles are not independent: two per person" if allele else ""))
    return out


def _allocate(t: Table, fj: int, nj: int) -> list[int] | None:
    """Whole counts for a column of frequencies that share one denominator ("0.10, 0.73, 0.16 of 182"), shared
    out by largest remainders so that they add up to the denominator, each within the rounding of its written
    frequency (19, 133, 30; not 18, 133, 29 = 180). None when the column is not such a whole (then each frequency
    is rounded by itself)."""
    raws = [r[fj] if fj < len(r) else None for r in t.rows]
    fs = [to_number(x) for x in raws]
    ns = {to_number(r[nj]) if nj < len(r) else None for r in t.rows}
    if len(fs) < 2 or None in fs or len(ns) != 1 or None in ns:
        return None
    n = next(iter(ns))
    if not float(n).is_integer() or n <= 0 or not all(0 <= f <= 1 for f in fs):
        return None
    n = int(n)
    halves = [0.5 * 10 ** -_decimals(str(x)) for x in raws]
    if abs(sum(fs) - 1) > sum(halves) + 1e-9:  # not the shares of one whole
        return None
    lo = [max(0, math.ceil((f - h) * n - 1e-9)) for f, h in zip(fs, halves)]
    hi = [min(n, math.floor((f + h) * n + 1e-9)) for f, h in zip(fs, halves)]
    counts = [min(max(math.floor(f * n), a), b) for f, a, b in zip(fs, lo, hi)]
    rem = [f * n - c for f, c in zip(fs, counts)]
    left = n - sum(counts)
    order = sorted(range(len(fs)), key=lambda i: -rem[i]) if left > 0 else sorted(range(len(fs)), key=lambda i: rem[i])
    while left:
        step = 1 if left > 0 else -1
        i = next((i for i in order if lo[i] <= counts[i] + step <= hi[i]), None)
        if i is None:
            return None
        counts[i] += step
        left -= step
        order.remove(i)
        if not order:  # every count moved once: start over with the updated remainders
            rem = [f * n - c for f, c in zip(fs, counts)]
            order = sorted(range(len(fs)), key=lambda k: -rem[k] if left > 0 else rem[k])
    return counts
