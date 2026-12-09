"""Dossier: status in the hackathon's words, statistics that contradict a claim, papers that cannot be reviewed.

Run:  python -m pytest -q tests/test_dossier_extra.py
"""

from pathlib import Path

from paperaudit import dossier
from paperaudit.dossier import (NOT_REVIEWABLE, STATUS_OF, ClaimCheck, claim_status, find_paper, not_reviewable,
                                review_paper, stat_question, to_markdown)
from paperaudit.html import md_to_html
from paperaudit.model import Document, Kind, Sentence
from paperaudit.stats import Stat, text_checks
from paperaudit.verify import _NAME_NUMBERS

STRITT = ("The allele frequency of APOE-e4 in 30 random affected patients was 0.50 ± 0.06; the allele frequency "
          "of APOE-e4 in 91 age-matched unrelated controls was 0.16 ± 0.03 (Z = 2.44, P = 0.014).")


def _check(verdict="Supported", **kw):
    claim = "The frequency was 0.50 in patients and 0.16 in controls."
    base = dict(n=5, claim=claim, type="result",
                stated_at=["[p · paper.pdf · p. 1 · abstract · sentence p1.s13]"], verdict=verdict, rationale="",
                evidence=[{"quote": "In the results, " + claim, "role": "supports",
                           "cite": "[p · paper.pdf · p. 3 · results · sentence p3.s2]"}])
    base.update(kw)
    return ClaimCheck(**base)


def _doc(texts, scanned=0, pages=0):
    sents = [Sentence(id=f"p1.s{i}", text=t, page=1, section="results", kind=Kind.TEXT) for i, t in enumerate(texts, 1)]
    d = Document(title="t", source="t.pdf", sentences=sents)
    if pages:
        d.scanned_pages, d.page_count = scanned, pages
    return d


# ------------------------------------------------------------------ status

def test_status_mapping():
    expected = {"Supported": "VERIFIED", "Partially supported": "CANNOT BE ASSESSED",
                "Not supported": "CONTRADICTED", "Cannot be assessed": "CANNOT BE ASSESSED"}
    assert STATUS_OF == expected  # the hackathon's three labels
    for verdict, status in expected.items():
        s, basis, detail = claim_status(_check(verdict))
        assert s == status and basis
        # a claim the evidence backs only in part is CANNOT BE ASSESSED, and says what part was verified
        assert detail == ("verified in part: the evidence backs only part of the claim; the rest could not be checked"
                          if verdict == "Partially supported" else "")


def test_basis():
    data_cell = [{"number": "0.50", "cite": "[p · data/a.csv, row 2]", "how": "cell"}]
    assert claim_status(_check(data=data_cell))[1] == "data cell"
    assert claim_status(_check(data=[dict(data_cell[0], transcription=True)]))[1] == "paper's own transcription"
    assert claim_status(_check(data=[{"number": "P<0.01", "cite": "[p]", "how": "recomputed"}]))[1] == "recomputed from data"
    fig = [{"quote": "Fig. 2. ...", "cite": "[p · paper.pdf · p. 3 · body · Figure 2 · sentence p3.s32]", "role": "supports"}]
    assert claim_status(_check(evidence=fig))[1] == "figure only"
    txt = [{"quote": "x", "cite": "[p · paper.pdf · p. 3 · results · sentence p3.s2]", "role": "supports"}]
    assert claim_status(_check(evidence=txt))[1] == "text only"


def test_statistics_contradict_a_supported_claim():
    st = Stat("two-estimates", "(0.5 - 0.16) / sqrt(0.06² + 0.03²) = 5.07; the paper writes Z = 2.44", False,
              "[p · paper.pdf · p. 1 · abstract · sentence p1.s13]", "Z = 2.44", "Z = 5.07", "major", "print(1)", "p1.s13")
    c = _check("Supported")
    status, basis, detail = claim_status(c, [(st, "reproduction/reproduce_02.py")])
    assert status == "CONTRADICTED" and basis == "statistics recomputed"
    assert "internal statistics do not add up" in detail and "reproduction/reproduce_02.py" in detail
    assert c.verdict == "Supported"  # the verdict itself is never changed
    # sentence ids match exactly: p1.s1 is not p1.s13
    assert dossier._stated_sids(c) == {"p1.s13"}
    q = stat_question(st, "reproduction/reproduce_02.py", [5])
    assert "5.07" in q and "2.44" in q and "reproduce_02.py" in q
    # recomputed Z larger than published: SD-for-SE would make it larger still, so it is never proposed
    assert "standard deviations" not in q and "another test" in q and "typographical" in q


def test_two_estimates_direction():
    stats = text_checks(_doc([STRITT]), "p", "paper.pdf")
    two = [s for s in stats if s.kind == "two-estimates"]
    assert two and not two[0].consistent and two[0].severity == "major"
    assert "larger than reported" in two[0].direction and "holds" in two[0].direction
    assert two[0].direction in two[0].what


def test_test_vs_p_direction():
    stats = text_checks(_doc(["The difference was significant (Z = 1.2, P = 0.01)."]), "p", "paper.pdf")
    st = [s for s in stats if s.kind == "test-vs-P"][0]
    assert not st.consistent and "overstated" in st.direction


# ------------------------------------------------------------------ not reviewable

def test_not_reviewable_reasons():
    assert any("no main claim" in r for r in not_reviewable(_doc(["A sentence."] * 30), [], "paper.pdf"))
    # a short paper whose claims were judged is reviewable (fix 5)
    assert not_reviewable(_doc(["A sentence."] * 5), [_check()], "paper.pdf") == []
    # most pages scanned AND too little text read: not reviewable; image pages next to a text that was read: reviewable
    assert any("scanned" in r for r in not_reviewable(_doc(["A sentence."] * 5, scanned=3, pages=4), [_check()], "paper.pdf"))
    assert not_reviewable(_doc(["A sentence."] * 30, scanned=3, pages=4), [_check()], "paper.pdf") == []
    assert not_reviewable(_doc(["A sentence."] * 30, scanned=1, pages=4), [_check()], "paper.pdf") == []


def test_zero_claims_is_not_accepted(tmp_path):
    (tmp_path / "paper.md").write_text("# Notes\n\nNothing here.\n", encoding="utf-8")
    d = review_paper(tmp_path, llm=None, run_code=False)
    assert d["claims"] == []
    assert d["recommendation"]["decision"] == NOT_REVIEWABLE
    assert d["recommendation"]["confidence"] == "low"
    assert any(m["text"].startswith("Not reviewable") for m in d["reporting_gaps"]["missing_information"])
    assert d["status_counts"] == {"VERIFIED": 0, "CONTRADICTED": 0, "CANNOT BE ASSESSED": 0}


# ------------------------------------------------------------------ an inconclusive recomputation is not an accusation

class _FakeLLM:
    name = "fake"

    def complete_json(self, system, user, max_tokens=0):
        raise RuntimeError("offline")


def test_recompute_differs_is_neutral(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    (tmp_path / "paper.md").write_text(
        "# A study\n\n## Results\n\n" + " ".join(f"Finding number {i} was observed in the cohort." for i in range(25))
        + " The median age at diagnosis was 64 years in the cohort.\n", encoding="utf-8")
    (tmp_path / "data" / "ages.csv").write_text("patient,age\n1,58\n2,60\n3,62\n", encoding="utf-8")
    from paperaudit.model import AuditReport, Claim, ClaimAudit, ClaimType, Evidence, Verdict

    def fake_audit(doc, **kw):  # one claim, judged supported by its own Results sentence
        s = next(s for s in doc.sentences if "median age" in s.text)
        a = ClaimAudit(Claim("c1", s.text, ClaimType.RESULT, [s.id], s.section), Verdict.SUPPORTED, 0.8,
                       [Evidence(s.id, s.text, "reports", s.page)], "")
        return AuditReport(doc.title, doc.source, "fake", [a])

    monkeypatch.setattr(dossier, "audit", fake_audit)
    monkeypatch.setattr(dossier, "recompute", lambda claim, bundle, llm: {
        "status": "differs", "value": 60.0, "reported": "64", "table": "data/ages.csv", "quantity": "median age",
        "detail": "recomputed 60, the paper reports 64"})
    d = review_paper(tmp_path, llm=_FakeLLM(), run_code=False)
    c = next(c for c in d["claims"] if "64" in c["claim"])
    assert c["recomputed"]["status"] == "differs"
    assert not any("ecomput" in i for i in c["issues"])
    assert not any("64" in q and "60" in q for q in d["questions_for_authors"])
    assert not any("ecomputation" in m["text"] for m in d["reporting_gaps"]["missing_information"])
    md = to_markdown(d)
    assert ("claim 1: not reproduced by the tool — its code gave median age = 60 from data/ages.csv, the paper "
            "reports 64") in md and "not counted against the paper" in md


# ------------------------------------------------------------------ files, names, rendering

def test_find_paper_skips_companion_pdfs(tmp_path):
    (tmp_path / "Smith_SI_appendix.pdf").write_bytes(b"x" * 5000)
    (tmp_path / "supplementary.pdf").write_bytes(b"x" * 4000)
    (tmp_path / "smith2020.pdf").write_bytes(b"x" * 100)
    assert find_paper(tmp_path).name == "smith2020.pdf"
    (tmp_path / "smith2020.pdf").unlink()
    assert find_paper(tmp_path).name == "Smith_SI_appendix.pdf"  # nothing else: today's behaviour
    (tmp_path / "paper.pdf").write_bytes(b"x")
    assert find_paper(tmp_path).name == "paper.pdf"


def test_name_numbers_are_not_results():
    from paperaudit.retrieve import numbers

    t = "APOE4 and type 4 allele on chromosome 19q13.2, IDH1 R132 and IL-6 in 12.5% of 64 grade 4 tumours"
    assert numbers(_NAME_NUMBERS.sub(" ", t)) == {"12.5", "64"}


def test_markdown_table_and_status_tags():
    html = md_to_html("| # | Claim | Status |\n|---|---|---|\n| 1 | x | CANNOT BE ASSESSED |\n\n### Claim 1 — CONTRADICTED\n")
    assert "<table>" in html and "<td>1</td>" in html
    assert 'v-cannot">CANNOT BE ASSESSED</span>' in html and 'v-not">CONTRADICTED</span>' in html


def test_find_paper_still_prefers_paper_pdf(tmp_path):
    (tmp_path / "paper.pdf").write_bytes(b"x")
    (tmp_path / "big.pdf").write_bytes(b"x" * 9999)
    assert find_paper(Path(tmp_path)).name == "paper.pdf"


# ------------------------------------------------------------------ fixes of 7 Dec: helpers

SID = "p1.s3"
CITE = f"[p · paper.pdf · p. 1 · results · sentence {SID}]"


def _claim(n=1, claim="The rate was 0.50 in patients.", verdict="Supported", **kw):
    c = dict(n=n, claim=claim, type="result", stated_at=[CITE], verdict=verdict,
             rationale="Key terms and figures of the claim reappear in the cited passages. The cited passages state the result.",
             evidence=[{"quote": claim, "cite": CITE, "role": "reports"},  # its own sentence, and a passage that backs it
                       {"quote": "As the results table shows, " + claim, "role": "supports",
                        "cite": "[p · paper.pdf · p. 4 · results · sentence p4.s9]"}],
             data=[], issues=[], raw_verdict="supported",
             recomputed=None, status="", basis="", status_detail="")
    c.update(kw)
    return c


def _dossier(claims, sentences=(), problems=()):
    """A dossier dict as review_paper writes it, with the statistics redone from the given sentences."""
    stats = text_checks(_doc(["Filler."] * 2 + list(sentences)), "p", "paper.pdf") if sentences else []
    return {"paper_id": "p", "title": "t", "key_findings": [], "paper_file": "paper.pdf", "summary": "s",
            "claims": claims, "status_counts": {},
            "data_and_code_check": {"verified": [], "failed": [], "reproduced_numbers": [], "conflicts": [],
                                    "recomputations": [], "statistics": dossier._stat_entries(stats),
                                    "could_not_run": [], "code": [], "files_read": [], "supplements_read": []},
            "reporting_gaps": {"documented_problems": list(problems), "missing_information": [], "methods_concerns": []},
            "questions_for_authors": [], "recommendation": {"decision": "", "confidence": "", "reason": ""},
            "stats": {"verdicts": {}, "statuses": {}}}


# 1) refresh_status after the citation check lowers a verdict
def test_refresh_status_after_verdict_lowered():
    d = _dossier([_claim(1), _claim(2, "The rate was 0.16 in controls.")])
    dossier.refresh_status(d)
    assert d["status_counts"]["VERIFIED"] == 2 and d["recommendation"]["decision"] == "Accept"
    d["claims"][1]["verdict"] = "Partially supported"  # what citecheck does when no quote is found again
    dossier.refresh_status(d)
    assert d["claims"][1]["status"] == "CANNOT BE ASSESSED" and d["claims"][0]["status"] == "VERIFIED"
    assert d["claims"][1]["status_detail"].startswith("verified in part")
    assert d["status_counts"] == {"VERIFIED": 1, "CONTRADICTED": 0, "CANNOT BE ASSESSED": 1}
    assert d["stats"]["statuses"] == d["status_counts"] and d["stats"]["verdicts"]["Partially supported"] == 1
    assert ("1 of 2 main claims VERIFIED, 0 CONTRADICTED, 1 CANNOT BE ASSESSED (1 of them verified in part)"
            in d["recommendation"]["reason"])
    assert d["recommendation"]["decision"] == "Minor revision"
    md = to_markdown(d)
    assert "**1** VERIFIED · **0** CONTRADICTED · **1** CANNOT BE ASSESSED" in md
    assert "| 2 | The rate was 0.16 in controls. | CANNOT BE ASSESSED |" in md


# 2) "holds" only for a backed claim that is not a statement of no difference
def test_holds_not_with_a_data_conflict():
    s = "The response rate was 0.62 vs 0.41 (0.50 ± 0.06 vs 0.16 ± 0.03, Z = 2.44)."
    conflict = [{"number": "0.62", "cite": "[p · data/r.csv, row 2]", "how": "conflict: data hold 0.52"}]
    d = _dossier([_claim(1, s, "Not supported", data=conflict)], [s])
    assert "holds" in d["data_and_code_check"]["statistics"][0]["direction"]
    dossier.refresh_status(d)
    assert d["claims"][0]["status"] == "CONTRADICTED"
    assert d["recommendation"]["decision"] == "Major revision"
    assert "does not overturn" not in d["recommendation"]["reason"]
    assert "the stated difference holds" not in d["recommendation"]["reason"]
    # the same sentence, backed and without a conflict: the understated significance does hold
    d = _dossier([_claim(1, s, "Supported")], [s])
    dossier.refresh_status(d)
    assert d["recommendation"]["decision"] == "Minor revision" and "does not overturn" in d["recommendation"]["reason"]


def test_holds_not_for_a_no_difference_claim():
    s = "There was no difference between groups (t(40)=4.0, P = 0.08)."
    st = [x for x in text_checks(_doc([s]), "p", "paper.pdf") if x.kind == "test-vs-P"][0]
    assert not st.consistent and st.severity == "major"
    assert "holds" not in st.direction and "contradicts" in st.direction
    d = _dossier([_claim(1, s, "Supported")], [s])
    dossier.refresh_status(d)
    assert d["claims"][0]["status"] == "CONTRADICTED"
    assert not dossier._holds(d["claims"][0], [{"direction": "x; the stated difference holds"}])  # the claim itself
    assert d["recommendation"]["decision"] == "Major revision"
    assert "does not overturn" not in d["recommendation"]["reason"]


# 3) a claim CONTRADICTED by its own statistics reads coherently in the markdown
def test_contradicted_by_statistics_markdown():
    d = _dossier([_claim(5, STRITT, "Supported")], [STRITT])
    dossier.refresh_status(d)
    c = d["claims"][0]
    assert c["status"] == "CONTRADICTED" and c["verdict"] == "Supported"
    md = to_markdown(d)
    block = md.split("### Claim 5")[1].split("## Data and code check")[0]
    assert "verdict: Supported" not in block
    assert "text check: the passages state the claim" in block
    assert "but its own statistics do not add up" in block and "reproduction/reproduce_02.py" in block
    failed = md.split("**Failed**")[1].split("**Could not be run**")[0]
    assert "- none" not in failed and "Z = 2.44" in failed and "(claim 5: CONTRADICTED)" in failed


# 4) the rival explanations follow the direction of the difference
def test_stat_hypotheses_follow_direction():
    larger = Stat("two-estimates", "w", False, "[c]", "Z = 2.44", "Z = 5.07", "major")
    smaller = Stat("two-estimates", "w", False, "[c]", "Z = 5.07", "Z = 2.44", "major")
    ql, qs = stat_question(larger, "", []), stat_question(smaller, "", [])
    assert "standard deviations" not in ql and "continuity correction" in ql
    # no "± per chromosome rather than per person, 2.1 times" explanation: that basis changes a SE by √2 at most
    assert "2.1 times" not in ql and "per chromosome rather than per person" not in ql
    assert "standard deviations rather than standard errors" in qs
    under = [x for x in text_checks(_doc(["Groups differed (t(40)=4.0, P = 0.08)."]), "p", "f") if x.kind == "test-vs-P"][0]
    over = [x for x in text_checks(_doc(["The difference was significant (Z = 1.2, P = 0.01)."]), "p", "f")
            if x.kind == "test-vs-P"][0]
    assert under.sign == "smaller" and over.sign == "larger"
    assert "one-sided" not in stat_question(under, "", []) and "fewer degrees of freedom" in stat_question(under, "", [])
    assert "one-sided" in stat_question(over, "", [])


# 5) "not reviewable" only with no claim (or a scanned paper); the question fits the kind of file
def test_short_paper_keeps_its_recommendation(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "paper.md").write_text(
        "# A trial of drug X\n\n## Abstract\n\nIn 400 patients of the Framingham Heart Study, drug X lowered "
        "systolic pressure. The response rate was 0.62 in the treated group and 0.41 in the placebo group "
        "(P = 0.003).\n\n## Results\n\nThe response rate was 0.52 in the treated group and 0.41 in the placebo "
        "group.\n", encoding="utf-8")
    (tmp_path / "data" / "response.csv").write_text("group,patients,response_rate\ntreated group,200,0.52\n"
                                                    "placebo group,200,0.41\n", encoding="utf-8")
    d = review_paper(tmp_path, llm=None, run_code=False)
    assert d["recommendation"]["decision"] != NOT_REVIEWABLE
    assert any(c["status"] == "CONTRADICTED" and "0.62" in c["claim"] for c in d["claims"])
    assert not any(m["text"].startswith("Not reviewable") for m in d["reporting_gaps"]["missing_information"])


def test_unreadable_question_fits_the_file(tmp_path):
    (tmp_path / "paper.md").write_text("# Notes\n\nNothing here.\n", encoding="utf-8")
    d = review_paper(tmp_path, llm=None, run_code=False)
    q = d["questions_for_authors"][0]
    assert "paper.md" in q and "PDF" not in q and "text layer" not in q
    assert "text layer" in dossier._unreadable_question("paper.pdf", True)


# 6) a claim resting on a figure that a published correction changes is never a clean VERIFIED
def test_correction_lowers_status_and_marks_pre_correction_numbers():
    issue = "Rests on figure 1, which a published correction changes (supplements/correction.pdf)."
    rec = [{"number": "P<0.001", "how": "recomputed",
            "cite": "[p · data/figure_1_counts.csv, columns 'cases' / 'n', rows 2-4 · trend test recomputed: P = 7.5e-06]"}]
    whole = {"text": "A published correction changes the paper: In Figure 1, the curves are incorrect.", "cite": "[c]"}
    d = _dossier([_claim(12, data=rec, issues=[issue]), _claim(4, "The rate was 0.16 in controls.", issues=[issue])],
                 problems=[whole])
    dossier.refresh_status(d)
    c12, c4 = d["claims"]
    assert c12["status"] == c4["status"] == "CANNOT BE ASSESSED"
    assert c4["status_detail"] == "verified in part: rests on figure 1, changed by a published correction"
    assert c12["basis"] == "recomputed from data (pre-correction numbers)" and c4["basis"] == "text only"
    assert "**Verified in part: rests on figure 1, changed by a published correction.**" in to_markdown(d)
    # the correction names panel A; the data are panel B's counts: not pre-correction numbers
    panel = {"text": "A published correction changes the paper: In Figure 1, Panel A, the curves are incorrect.",
             "cite": "[c]"}
    rec_b = [dict(rec[0], cite=rec[0]["cite"].replace("figure_1_counts", "figure_1b_counts"))]
    d = _dossier([_claim(12, data=rec_b, issues=[issue])], problems=[panel])
    dossier.refresh_status(d)
    assert d["claims"][0]["status"] == "CANNOT BE ASSESSED" and d["claims"][0]["basis"] == "recomputed from data"


# 7) a number that the data hold is never also "not found"
def test_number_found_in_data_is_not_missing():
    f = dossier._drop_found_numbers
    assert f(["Numbers not found in the cited evidence: 0.11"], ["0.11"]) == []
    assert f(["Numbers not found in the cited evidence: 0.11, 0.49", "Causal wording"], ["0.11", "0.595"]) == \
        ["Numbers not found in the cited evidence: 0.49", "Causal wording"]
    assert f(["Numbers not found in the cited evidence: 0.49"], []) == ["Numbers not found in the cited evidence: 0.49"]


def test_number_in_the_backing_row_is_shown(tmp_path):
    from paperaudit.data import find_conflicts, find_support, load_data

    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "t3.csv").write_text(
        "model,c_statistic_without_score,c_statistic_with_score,p_value_for_difference\n"
        "Sex,0.534,0.581,0.01\nSex and self-reported family history,0.595,0.615,0.11\n"
        "Clinical risk factors,0.900,0.901,0.49\n", encoding="utf-8")
    b = load_data(tmp_path)
    claim = ("In a model adjusted for clinical risk factors, the C statistic was 0.900 without the genotype score "
             "and 0.901 with the score (P = 0.49).")
    hits = find_support(claim, b)
    extra = dossier._same_row_numbers(claim, hits, find_conflicts(claim, b), b)
    shown = {s for s, _ in hits} | {s for s, _ in extra}
    assert {"0.900", "0.901", "0.49"} <= shown
    assert all("Clinical risk factors" in f.where for _, f in hits + extra)


# 8) collection summary: honest headings, status words, CONTRADICTED claims named
def test_collection_headings_and_status_words(tmp_path):
    from paperaudit.collection import collection_markdown, summarize_collection

    a = _dossier([_claim(5, STRITT, "Supported"), _claim(1, "APOE binds amyloid.", "Cannot be assessed",
                                                         stated_at=["[p · paper.pdf · p. 1 · abstract · sentence p1.s1]"])],
                 [STRITT])
    b = _dossier([_claim(1, "The rate was 0.16 in controls.", "Partially supported")])
    for pid, d in (("03_Strittmatter", a), ("05_Mathys", b)):
        d["paper_id"] = pid
        dossier.refresh_status(d)
        (tmp_path / pid).mkdir()
    s = summarize_collection([a, b], tmp_path)
    s["findings_compared"] = [
        {"topic": "APOE", "relation": "same topic, not compared", "why": "", "a": {"paper": "A", "cite": "[a]"},
         "b": {"paper": "B", "cite": "[b]"}},
        {"topic": "KRAS", "relation": "consistent", "why": "same direction", "a": {"paper": "A", "cite": "[a]"},
         "b": {"paper": "B", "cite": "[b]"}}]
    md = collection_markdown(s)
    comp = md.split("compared and not in conflict:")[1].split("Findings on the same topic, not compared:")[0]
    assert "KRAS" in comp and "APOE" not in comp
    assert "APOE" in md.split("Findings on the same topic, not compared:")[1].split("##")[0]
    need = md.split("## Further evidence needed")[1].split("## Recommendations")[0]
    assert "1 CONTRADICTED, 1 CANNOT BE ASSESSED\n" in need
    assert "claim 5 CONTRADICTED (internal statistics do not add up" in need
    assert "0 CONTRADICTED, 0 CANNOT BE ASSESSED (1 of them verified in part)" in need
    assert "partially supported" not in need and "cannot be assessed," not in need


# 9) companion-file names: whole words only
def test_find_paper_companion_words(tmp_path):
    (tmp_path / "Smith_Supplementary_Information.pdf").write_bytes(b"x" * 9000)
    (tmp_path / "nr-reporting-summary.pdf").write_bytes(b"x" * 8000)
    (tmp_path / "Vitamin_D_Supplementation_Trial.pdf").write_bytes(b"x" * 100)
    assert find_paper(tmp_path).name == "Vitamin_D_Supplementation_Trial.pdf"
    (tmp_path / "Vitamin_D_Supplementation_Trial.pdf").unlink()
    (tmp_path / "Reporting_of_adverse_events.pdf").write_bytes(b"x" * 100)
    assert find_paper(tmp_path).name == "Reporting_of_adverse_events.pdf"
    for name in ("paper_SI.pdf", "SupplementaryInfo.pdf", "41586_2019_MOESM1_ESM.pdf", "erratum.pdf", "supp1.pdf",
                 "Appendix_A.pdf"):
        assert dossier._is_companion(Path(name).stem), name
    for name in ("Vitamin_D_Supplementation_Trial", "Reporting_of_adverse_events", "Simvastatin", "single_cell"):
        assert not dossier._is_companion(name), name


# extra: a rate column is not a count of cases (it used to crash the statistics and drop the text ones too)
def test_rate_column_is_not_a_count(tmp_path):
    from paperaudit.data import load_data
    from paperaudit.stats import data_checks

    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "response.csv").write_text("group,patients,response_rate\ntreated,200,0.52\nplacebo,200,0.41\n",
                                                    encoding="utf-8")
    assert data_checks(load_data(tmp_path), "p") == []


# ------------------------------------------------------------------ fixes of 7 Dec (v13d)

def _fake_review(tmp_path, monkeypatch, claim, backing=(), verdict=None, section="results", rationale="",
                 corrections=None, data=None):
    """review_paper on a Markdown paper whose one claim is judged by a fake audit: `claim` is stated in `section`,
    `backing` are other sentences of the Results given as its evidence; `corrections` are the sentences of a
    published correction (supplements/correction.pdf); `data` a CSV text for data/t.csv."""
    from paperaudit.model import AuditReport, Claim, ClaimAudit, ClaimType, Evidence, Verdict

    filler = " ".join(f"Item {i} was recorded for the cohort." for i in range(22))
    head = "Abstract" if section == "abstract" else "Results"
    body = f"# A study\n\n## {head}\n\n{claim}\n\n" + ("## Results\n\n" if head != "Results" else "") \
        + filler + " " + " ".join(backing) + "\n"
    (tmp_path / "paper.md").write_text(body, encoding="utf-8")
    if data:
        (tmp_path / "data").mkdir()
        (tmp_path / "data" / "t.csv").write_text(data, encoding="utf-8")
    if corrections:
        (tmp_path / "supplements").mkdir()
        (tmp_path / "supplements" / "correction.pdf").write_bytes(b"%PDF-1.4")
        real_load = dossier.load
        corr = Document(title="Correction", source="correction.pdf", sentences=[
            Sentence(id=f"p1.s{i}", text=t, page=1, section="body", kind=Kind.TEXT) for i, t in enumerate(corrections, 1)])
        monkeypatch.setattr(dossier, "load", lambda p: corr if str(p).endswith(".pdf") else real_load(p))
    v = verdict or Verdict.SUPPORTED

    def fake_audit(doc, **kw):
        s = next(s for s in doc.sentences if s.text.startswith(claim[:30]))
        ev = [Evidence(s.id, s.text, "reports", s.page)] if section == "results" and v != Verdict.UNSUPPORTED else []
        ev += [Evidence(b.id, b.text, "supports", b.page) for b in doc.sentences
               if any(b.text.startswith(x[:30]) for x in backing)]
        a = ClaimAudit(Claim("c1", s.text, ClaimType.RESULT, [s.id], s.section), v, 0.8, ev, rationale)
        return AuditReport(doc.title, doc.source, "fake", [a])

    monkeypatch.setattr(dossier, "audit", fake_audit)
    return review_paper(tmp_path, llm=None, run_code=False)


# 1) its own sentence is not evidence: VERIFIED needs something independent; a hedge without data is not checked
def test_circular_claim_cannot_be_assessed(tmp_path, monkeypatch):
    claim = "Approximately 15% of the missense mutations evaluated were predicted to alter protein function."
    unrelated = "NF1 point mutations were found in 16 of 105 tumours, 15% in total."  # 15% and one term: chance
    d = _fake_review(tmp_path, monkeypatch, claim, [unrelated])
    c = d["claims"][0]
    assert c["verdict"] == "Supported" and c["status"] == "CANNOT BE ASSESSED"
    assert c["status_detail"] == dossier.CIRCULAR
    assert d["recommendation"]["confidence"] == "low"  # the self-quote is not counted as traced evidence
    md = to_markdown(d)
    assert "(the claim's own sentence)" in md and "**The paper states this; the tool found nothing independent" in md
    # an independent passage (a figure and two key terms) makes it VERIFIED
    c2 = _claim(1, "The response rate was 0.62 in the treated group.")
    d2 = _dossier([c2])
    dossier.refresh_status(d2)
    assert d2["claims"][0]["status"] == "VERIFIED"
    # a speculative explanation with no data stays unchecked, whatever passage repeats its words
    c3 = _claim(1, "The numbers of DEGs were smaller in glia, probably owing to reduced power in rare cell types.")
    d3 = _dossier([c3])
    dossier.refresh_status(d3)
    assert d3["claims"][0]["status"] == "CANNOT BE ASSESSED" and d3["claims"][0]["verdict"] == "Supported"


# 2) "no evidence" only when nothing is shown; "No passage ..." said once
def test_headline_wording_and_single_no_passage(tmp_path, monkeypatch):
    from paperaudit.model import Verdict

    own = _claim(3, "The rate was 0.50 in patients.", stated_at=["[p · paper.pdf · p. 1 · abstract · sentence p1.s3]"])
    own["evidence"] = own["evidence"][:1]
    none_ = _claim(4, "APOE binds amyloid with high avidity.", "Cannot be assessed", evidence=[],
                   stated_at=["[p · paper.pdf · p. 1 · abstract · sentence p1.s4]"])
    d = _dossier([own, none_])
    dossier.refresh_status(d)
    keys = " ".join(k["text"] for k in d["key_findings"])
    assert "Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it" in keys
    assert "has no evidence" not in keys  # what the tool found, never that the paper has no evidence
    assert "Headline claim 4 — no passage matching this claim was found by the tool" in keys
    d = _fake_review(tmp_path, monkeypatch, "In vitro, apolipoprotein E binds the peptide with high avidity.",
                     verdict=Verdict.UNSUPPORTED, section="abstract", rationale="No passage in the paper backs this claim.",
                     data="group,people\npatients,30\ncontrols,91\n")
    r = d["claims"][0]["rationale"]
    assert r.count("No passage") == 1 and r == "No passage matching this claim was found by the tool in the paper or its data."


# 3) shares of a whole: one level that agrees, while the levels named next to it do not, is no data support
def test_breakdown_needs_every_share(tmp_path):
    from paperaudit.data import find_support, load_data

    (tmp_path / "data").mkdir()
    rows = ["I"] * 189 + ["II"] * 514 + ["III"] * 321
    (tmp_path / "data" / "s2.csv").write_text("sample,AJCC Stage\n" + "".join(f"{i},{s}\n" for i, s in enumerate(rows)),
                                              encoding="utf-8")
    b = load_data(tmp_path)
    claim = ("The most common AJCC stage was stage II, accounting for 49% of patients, with the remaining patients "
             "harboring stage I (20%) or stage III (31%) disease.")
    assert not [f for _, f in find_support(claim, b) if "rows with" in f.where]
    right = "The AJCC stage was stage II in 50% of samples, stage I in 18% and stage III in 31%."
    assert {s for s, f in find_support(right, b) if "rows with" in f.where} == {"50%", "18%", "31%"}
    assert find_support("Stage III AJCC disease was found in 31% of samples.", b)  # one share alone: unchanged


# 4a) a correction of funding / grant numbers that ends "These errors have been corrected online" is administrative
def test_admin_correction_is_context_only(tmp_path, monkeypatch):
    claim = "The incidence of diabetes was 12.5 percent in the top genotype score group of the cohort."
    back = "Figure 1 shows that the incidence of diabetes in the top genotype score group was 12.5 percent."
    d = _fake_review(tmp_path, monkeypatch, claim, [back], corrections=[
        "In the Acknowledgements section of this Article, the funding statement should have included that the work "
        "was supported in part by the Cure Alzheimer's Fund (CAF).",
        "In addition, the final NIH grant acknowledged should have been 'U01MH119509' instead of 'RF1AG054012'.",
        "These errors have been corrected online."])
    gaps = d["reporting_gaps"]
    assert not any("correction" in p["text"] for p in gaps["documented_problems"])
    assert any(m.get("kind") == "context" and "administrative content only" in m["text"]
               for m in gaps["missing_information"])
    assert not any("published correction" in q for q in d["questions_for_authors"])
    assert d["claims"][0]["status"] == "VERIFIED" and "correction" not in d["recommendation"]["reason"]


# 4b) a correction that only redraws a figure panel does not lower a claim; one of another panel neither
def test_redrawn_figure_is_a_note(tmp_path, monkeypatch):
    claim = "The incidence of diabetes was 12.5 percent in the top genotype score group of the cohort."
    back = "Figure 1 shows that the incidence of diabetes in the top genotype score group was 12.5 percent."
    meigs = ["In Table 2, the footnote symbol next to the P",
             "Value column head should be deleted, and in the data for rs864745, the value under Published P Value "
             "should read 4.6x10-5. In Figure 1, Panel A, the curves are incorrect relative to the y axis. We regret "
             "the errors. Both the table and the figure have been corrected at"]
    d = _fake_review(tmp_path, monkeypatch, claim, [back], corrections=meigs)
    c = d["claims"][0]
    assert c["status"] == "VERIFIED" and not any(i.startswith("Rests on") for i in c["issues"])
    assert c["notes"] == ["The published correction's change to figure 1A is a redraw and does not change this "
                          "claim's numbers (supplements/correction.pdf)."]
    probs = [p["text"] for p in d["reporting_gaps"]["documented_problems"]]
    assert not any("rests on" in p for p in probs) and any("changes the paper" in p for p in probs)  # the table fix
    assert "rests on" not in d["recommendation"]["reason"] and not any("rests on" in k["text"] for k in d["key_findings"])
    assert "- note: The published correction's change to figure 1A is a redraw" in to_markdown(d)
    # a number of panel A changed, the claim is about panel B: not lowered either
    (tmp_path / "x").mkdir()
    d = _fake_review(tmp_path / "x", monkeypatch, claim, [back.replace("Figure 1 shows", "Fig. 1B shows")],
                     corrections=["In Figure 1, Panel A, the value under the first bar should read 0.41."])
    assert d["claims"][0]["status"] == "VERIFIED" and not d["claims"][0]["notes"]
    # the same number change in the figure the claim rests on: lowered, as before
    (tmp_path / "y").mkdir()
    d = _fake_review(tmp_path / "y", monkeypatch, claim, [back],
                     corrections=["In Figure 1, the value under the first bar should read 0.41."])
    assert d["claims"][0]["status"] == "CANNOT BE ASSESSED"
    assert d["claims"][0]["status_detail"].startswith("verified in part")


# 5) every figure of the claim in the very data row that backs it: VERIFIED, without "only part"
def test_every_figure_in_one_row_is_verified():
    row = "[p · data/table_3.csv, row 3 (Sex and self-reported family history), column '{}']"
    data = [{"number": n, "cite": row.format(col), "how": "cell", "transcription": True}
            for n, col in (("0.595", "c_without"), ("0.615", "c_with"), ("0.11", "p_value"))]
    c = _claim(7, "In a model adjusted for sex and self-reported family history of diabetes, the C statistic was "
                  "0.595 without the genotype score and 0.615 with the score (P = 0.11).", "Partially supported",
               data=data, rationale="Related passages found, but they do not cover every part of the claim. "
                                    "Only part of the claim is backed by the cited evidence.")
    d = _dossier([c])
    dossier.refresh_status(d)
    c = d["claims"][0]
    assert c["status"] == "VERIFIED" and c["verdict"] == "Partially supported"
    assert "Only part of the claim" not in c["rationale"] and "Only part of the claim" not in to_markdown(d)
    assert "data/table_3.csv, row 3" in c["rationale"]
    # one figure missing from the row: verified in part only, so CANNOT BE ASSESSED as a whole
    c2 = _claim(8, c["claim"].replace("0.11", "0.12"), "Partially supported", data=data[:2])
    d2 = _dossier([c2])
    dossier.refresh_status(d2)
    assert d2["claims"][0]["status"] == "CANNOT BE ASSESSED"
    assert d2["claims"][0]["status_detail"].startswith("verified in part")


# 6) a consistent statistic recomputed from the data about what the claim names backs an association claim
def test_recomputed_statistic_backs_association():
    from paperaudit.stats import Stat

    chi = Stat("chi2-2x2", "E4: 86/166 (familial_alzheimers) vs 29/182 (study_controls): chi-square(1) = 50.49, "
                           "P = 1.2e-12, odds ratio 5.67", True, "[p · data/table_1.csv, row 4 (E4)]", "",
               "chi2 = 50.49, P = 1.2e-12", "", "print(1)", term="E4")
    c = _claim(4, "Analysis of apolipoprotein E alleles demonstrated that there was a highiy significant assocition "
                  "of apolipoprotein E type 4 alele (APOEe4) and late-onset familial Alzheimer disease.",
               "Partially supported", evidence=[])
    other = _claim(2, "The rate of E2 carriers was lower, a highly significant difference.", evidence=[])
    d = _dossier([c, other])
    d["data_and_code_check"]["statistics"] = dossier._stat_entries([chi])
    dossier.refresh_status(d)
    c4, c2 = d["claims"]
    assert c4["status"] == "VERIFIED" and c4["basis"] == "statistics recomputed"
    assert "P = 1.2e-12" in c4["status_detail"] and c2["basis"] != "statistics recomputed"
    assert d["data_and_code_check"]["statistics"][0]["backs_claims"] == [4]
    md = to_markdown(d)
    assert "(backs claim 4)" in md and "do not add up" not in md.split("### Claim 4")[1].split("### Claim 2")[0]
    for t in ("ε4 allele", "epsilon 4", "APOE4", "APOE-e4"):
        assert dossier._term_pattern("E4").search(dossier._norm_terms(t)), t
    assert dossier._term_pattern("Total") is None and not dossier._term_pattern("E4").search("e45 or be4x")


# 7) a statistic with no published value is a new computation, not a reproduction
def test_new_computation_is_not_consistent():
    from paperaudit.stats import Stat

    new = Stat("chi2-2x2", "E2: 7/166 vs 18/182: chi-square(1) = 4.19, P = 0.041", True, "[c]", "", "chi2 = 4.19", "")
    old = Stat("test-vs-P", "Z = 2.44 gives P = 0.0147; the paper writes P = 0.014", True, "[c]", "Z = 2.44, P = 0.014",
               "P = 0.0147", "")
    d = _dossier([_claim(1)])
    d["data_and_code_check"]["statistics"] = dossier._stat_entries([new, old])
    dossier.refresh_status(d)
    e_new, e_old = d["data_and_code_check"]["statistics"]
    assert e_new["new_computation"] is True and e_old["new_computation"] is False
    md = to_markdown(d)
    assert "P = 0.041 — new computation (not reported in the paper)" in md
    assert "P = 0.014 — consistent" in md


# 8) the ± values are the binomial standard errors of the counts: say so; no "per chromosome, 2.1 times" story
def test_binomial_standard_errors_noted():
    two = [s for s in text_checks(_doc([STRITT]), "p", "paper.pdf") if s.kind == "two-estimates"][0]
    assert "n = 60 and 182 chromosomes" in two.note
    q = stat_question(two, "reproduction/reproduce_02.py", [5])
    assert "The ± values equal the binomial standard errors √(p(1−p)/n) for n = 60 and 182 chromosomes" in q
    assert "so the published Z cannot come from these numbers" in q and "per person" not in q
    # ± values that are no binomial SE of any count of the sentence: no such observation
    other = STRITT.replace("0.50 ± 0.06", "0.50 ± 0.11")
    two = [s for s in text_checks(_doc([other]), "p", "paper.pdf") if s.kind == "two-estimates"][0]
    assert two.note == "" and "binomial" not in stat_question(two, "", [5])


# 9) a manipulated laboratory treatment is an experiment: its causal wording is not an observational overclaim
def test_lab_treatment_is_not_causal_overclaim():
    from paperaudit.model import Claim, ClaimType
    from paperaudit.verify import heuristic_issues

    sents = [Sentence(id="m1", text="Tissue from a retrospective autopsy cohort was examined.", page=1,
                      section="methods", kind=Kind.TEXT)]
    doc = Document(title="t", source="t", sentences=sents)
    lab = Claim("c", "Formic acid pretreatment increased ApoE immunoreactivity, similar to the effect of formic acid "
                     "on the peptide.", ClaimType.RESULT, [])
    assert not any(i.startswith("Causal wording") for i in heuristic_issues(doc, lab, []))
    obs = Claim("c", "Smoking causes higher ApoE levels in plaques.", ClaimType.RESULT, [])
    assert any(i.startswith("Causal wording") for i in heuristic_issues(doc, obs, []))


# 10) collection: claims lowered by a real correction are named; data-access lines end at a whole sentence
def test_collection_correction_items_and_whole_sentences(tmp_path):
    from paperaudit.collection import _cut, collection_markdown, summarize_collection

    issue = "Rests on figure 1, which a published correction changes (supplements/correction.pdf)."
    d = _dossier([_claim(12, issues=[issue])])
    d["paper_id"] = "01_Meigs"
    d["reporting_gaps"]["missing_information"] = [{
        "kind": "availability", "cite": "[r]",
        "text": "Participant-level Framingham genetic and clinical data are managed under controlled access. The dbGaP "
                "entry describes access and available datasets. Framingham Heart Study in dbGaP"}]
    dossier.refresh_status(d)
    (tmp_path / "01_Meigs").mkdir()
    md = collection_markdown(summarize_collection([d], tmp_path))
    need = md.split("## Further evidence needed")[1]
    assert "claim 12 CANNOT BE ASSESSED (verified in part: rests on figure 1, changed by a published correction)" in need
    assert "data access: Participant-level Framingham genetic and clinical data are managed under controlled access. " \
           "The dbGaP entry describes access and available datasets.\n" in need
    assert _cut("could not be verified during assembly because the page returned a captcha", 40) == \
        "could not be verified during assembly…"
    # claims named in the list are cut at a word, never mid-word
    long_claim = ("fourth, for implementation in a screening setting, the test must be cost effective and amenable to "
                  "high throughput, factors that limit sequencing.")
    d2 = _dossier([_claim(12, long_claim, "Cannot be assessed", evidence=[])])
    d2["paper_id"] = "02_Cohen"
    dossier.refresh_status(d2)
    (tmp_path / "02_Cohen").mkdir()
    md = collection_markdown(summarize_collection([d2], tmp_path))
    assert "claim 12 CANNOT BE ASSESSED: fourth, for implementation in a screening setting, the test must be cost " \
           "effective and amenable to…" in md


# ------------------------------------------------------------------ fixes of 7 Dec (v13e review)

ABS = "[p · paper.pdf · p. 1 · abstract · sentence p1.s{}]"
RES = "[p · paper.pdf · p. 3 · results · sentence p3.s{}]"


# 1) a headline claim the tool found no passage for, whose finding other VERIFIED claims state: linked, never
#    "has no evidence"; the title's finding left CANNOT BE ASSESSED caps the confidence
def test_headline_claim_supported_by_verified_claims():
    title = _claim(1, "In vitro, apolipoprotein E in cerebrospinal fluid binds to synthetic 13A4 peptide (the primary "
                      "constituent of the senile plaque) with high avidity.", "Cannot be assessed", evidence=[],
                   stated_at=[ABS.format(8)])
    bound = _claim(11, "ApoE in CSF remained bound to immobilized ,BA4-(1-40) after washing with saline plus 5% SDS.",
                   stated_at=[RES.format(4)])
    denied = _claim(12, "ApoE did not bind to this immobilized 8A4 peptide in the cerebrospinal fluid assay.",
                    stated_at=[RES.format(6)])
    d = _dossier([title, bound, denied])
    d["title"] = "Apolipoprotein E: high-avidity binding to beta-amyloid and increased frequency of type 4 allele"
    dossier.refresh_status(d)
    c1 = d["claims"][0]
    assert d["claims"][1]["status"] == "VERIFIED"
    assert c1["status"] == "CANNOT BE ASSESSED" and c1["supported_by"] == [11]  # "did not bind" never supports it
    assert "supported by claim 11 (VERIFIED)" in c1["status_detail"] and "found by the tool" in c1["status_detail"]
    assert not any("Headline claim 1" in k["text"] for k in d["key_findings"])
    assert d["recommendation"]["confidence"] != "high"
    md = to_markdown(d)
    assert "- supported by claim 11 (VERIFIED)" in md and "no evidence in the paper" not in md
    # OCR forms of βA4 are one term
    for t in ("13A4", ",BA4", "8A4", "BA4", "βA4", "ßA4", "(A4-(1-40)"):
        assert "betaa4" in dossier._key_terms(f"ApoE binds {t} peptide"), t
    assert "betaa4" not in dossier._key_terms("CYP3A4 activity")


# 2) figure plates without a text layer next to a text that was read: reviewable, with a note
def test_figure_plates_do_not_make_a_paper_unreviewable():
    doc = _doc([f"Sentence number {i} of the results was read." for i in range(25)], scanned=6, pages=11)
    assert not_reviewable(doc, [_check()], "paper.pdf") == []
    assert "6 of 11 pages of paper.pdf are images" in dossier.scanned_note(doc, "paper.pdf")
    assert not_reviewable(_doc(["Few words."] * 5, scanned=6, pages=11), [_check()], "paper.pdf")
    assert dossier.scanned_note(_doc(["x"] * 25), "paper.pdf") == ""


# 3) counts of related persons or of alleles redone as independent observations: a rough check, not a reproduction
def test_rough_check_for_related_persons():
    sents = ["We genotyped SNPs in 2377 participants of the Framingham Offspring Study.",
             "There were 255 new cases of diabetes during 28 years of follow-up.",
             "Generalized estimating equations account for the presence of related persons in the sample.",
             "The mean (±SD) genotype score was 17.7±2.7 among subjects in whom diabetes developed and 17.1±2.6 among "
             "those in whom diabetes did not develop (P<0.001)."]
    doc = _doc(sents)
    two = [s for s in text_checks(doc, "p", "paper.pdf") if s.kind == "two-means"]
    assert two and two[0].consistent and "n = 255 and 2122" in two[0].what
    assert dossier._related_persons(doc) == "the paper accounts for related persons"
    two[0].rough = dossier._related_persons(doc)
    c = _claim(4, sents[3], stated_at=["[p · paper.pdf · p. 1 · results · sentence p1.s4]"], evidence=[])
    d = _dossier([c])
    d["data_and_code_check"]["statistics"] = dossier._stat_entries(two)
    dossier.refresh_status(d)
    c = d["claims"][0]
    assert c["status"] == "VERIFIED" and c["basis"] == "statistics recomputed (rough check)"
    assert "rough check assuming independent observations (the paper accounts for related persons); points the " \
           "same way as, but does not reproduce, the published P" in c["status_detail"]
    md = to_markdown(d)
    assert "reproduced" not in md and "not a reproduction" in md
    # a recomputed trend P on the same kind of sample: "consistent with a rough recomputation", never "reproduced"
    rec = {"number": "P<0.001", "how": "recomputed", "rough": "the paper accounts for related persons",
           "cite": "[p · data/f.csv, rows 2-4 · trend test recomputed: P = 7.5e-06]"}
    d = _dossier([_claim(12, sents[3] + " Incidence increased with the score (P<0.001).", data=[rec], evidence=[])])
    d["data_and_code_check"]["reproduced_numbers"] = [{"claim": 12, **rec}]
    dossier.refresh_status(d)
    assert d["claims"][0]["basis"] == "statistics recomputed (rough check)"
    md = to_markdown(d)
    assert "claim 12: P<0.001 consistent with a rough recomputation" in md and "reproduced by" not in md


# 4) a shared figure counts only when it is a figure of the result, about the same thing
def test_shared_figure_must_identify_the_result():
    f = dossier._figures
    assert not f("10 iterations of 10-fold crossvalidations") and not f("CI 1-40 and 12-28 peptides in 1993")
    assert set(f("360,000 (60%) of deaths")) == {"360000", "60%"} and set(f("a plateau at ~60 amplicons")) == {"60"}
    assert "95%" not in f("odds ratio 1.12 (95% CI, 1.07 to 1.17)") and "2.6" not in f("2.60 (95% CI)")
    assert not f("P<0.001 and 0.5") and set(f("12.0% of GBMs")) == set(f("in 12% of patients")) == {"12%"}
    # 95% of DEGs downregulated in inhibitory neurons is not 95% of DEGs perturbed in one cell type
    c5 = _claim(5, "Neurons showed a strong signature of repression: 75% of DEGs in excitatory and 95% in inhibitory "
                   "neurons were downregulated, whereas most DEGs in glia were upregulated.",
                evidence=[{"quote": "The vast majority of DEGs (95%) were perturbed only in neurons or in a single glial "
                                    "cell type, which indicates that these perturbations are strongly cell-type specific.",
                           "role": "supports", "cite": RES.format(45)}])
    others = [_claim(n, f"Neurons and DEGs result number {n} was seen.", stated_at=[RES.format(60 + n)])
              for n in range(6, 10)]
    peers = dossier.peer_context([c5] + others)
    assert dossier.independent_evidence(c5, peers) == []
    # claims of one paragraph do not check each other (sentences next to each other)
    a = _claim(11, "The mutation frequency in the Prevalence Screen was 24 mutations per Mb, increased from 1.5.",
               stated_at=[RES.format(20)], evidence=[{"quote": "The ratio in the Prevalence Screen was 14.8:1, higher "
                                                               "than 3.1:1 (24 mutations per Mb, 1.5 before).",
                                                      "role": "supports", "cite": RES.format(21)}])
    b = _claim(12, "The ratio in the Prevalence Screen was 14.8:1, higher than 3.1:1 (24 mutations per Mb, 1.5 before).",
               stated_at=[RES.format(21)])
    assert dossier.independent_evidence(a) and not dossier.independent_evidence(a, dossier.peer_context([a, b]))


# 5) the abstract's sentence and the results sentence that repeats it share one status; one is no check of the other
def test_same_statement_shares_status():
    s4 = ("The mean (±SD) genotype score was 17.7±2.7 among subjects in whom diabetes developed and 17.1±2.6 among "
          "those in whom diabetes did not develop (P<0.001).")
    s12 = s4[:-1] + ", and the cumulative incidence of diabetes increased significantly with the score (P<0.001)."
    rec = {"number": "P<0.001", "how": "recomputed", "cite": "[p · data/f.csv · trend test recomputed: P = 7.5e-06]"}
    c4 = _claim(4, s4, stated_at=[ABS.format(16)], evidence=[{"quote": s12, "role": "supports", "cite": RES.format(25)}])
    c12 = _claim(12, s12, stated_at=[RES.format(25)], data=[rec], evidence=[])
    d = _dossier([c4, c12])
    dossier.refresh_status(d)
    c4, c12 = d["claims"]
    assert (c4["status"], c4["basis"]) == (c12["status"], c12["basis"]) == ("VERIFIED", "recomputed from data")
    assert not dossier.independent_evidence(c4, dossier.peer_context(d["claims"]))
    assert "Claims 4 and 12 state the same result; they share one status." in c4["notes"]
    assert "the same statement as another claim (not independent)" in to_markdown(d)


# 6) the words of a block agree with its status
def test_block_words_follow_the_status():
    circ = _claim(2, "The antithrombin did not bind the peptide but a contaminant protein did.",
                  evidence=[{"quote": "Binding of proteins to the peptide can be studied by binding the peptide in vitro.",
                             "role": "supports", "cite": RES.format(64)}])
    others = [_claim(7, "ApoE protein bound the peptide after washing with saline.", stated_at=[RES.format(70)]),
              _claim(8, "The peptide bound the protein in the binding assay of the study.", stated_at=[RES.format(80)])]
    d = _dossier([circ] + others)  # its terms shared with the passage are those of every claim: not about it
    dossier.refresh_status(d)
    block = to_markdown(d).split("### Claim 2")[1].split("### Claim 7")[0]
    assert d["claims"][0]["status"] == "CANNOT BE ASSESSED"
    assert "- related passage (not independent):" in block and "- supports:" not in block
    assert "Key terms and figures of the claim reappear" not in block
    # VERIFIED by the statistics while the text check backed part of it: never "Only part of the claim is backed"
    from paperaudit.stats import Stat

    chi = Stat("chi2-2x2", "E4: 86/166 vs 30/182: chi-square(1) = 48.75, P = 2.9e-12", True, "[p · data/t.csv, row 4]",
               "", "chi2 = 48.75, P = 2.9e-12", "", "print(1)", term="E4",
               rough="alleles are not independent: two per person")
    c = _claim(4, "There was a highly significant association of the APOE e4 allele and familial Alzheimer disease.",
               "Partially supported", evidence=[], rationale="Related passages found, but they do not cover every part "
                                                             "of the claim. Only part of the claim is backed by the cited evidence.")
    d = _dossier([c])
    d["data_and_code_check"]["statistics"] = dossier._stat_entries([chi])
    dossier.refresh_status(d)
    assert d["claims"][0]["status"] == "VERIFIED" and "Only part of the claim" not in to_markdown(d)
    assert "points the same way as, but does not reproduce, the published result" in d["claims"][0]["status_detail"]


# 7) a correction is quoted from the start of its sentence and cut after a whole sentence; the redraw note is precise
def test_correction_quoted_from_its_start(tmp_path, monkeypatch):
    claim = "The incidence of diabetes was 12.5 percent in the top genotype score group of the cohort."
    back = "Figure 1 shows that the incidence of diabetes in the top genotype score group was 12.5 percent."
    corr = ["Genotype Score in Addition to Common Risk Factors . In Table 2, the footnote symbol next to the P",
            "Value column head should be deleted, and in the data for rs864745, the value under Published P Value "
            "should read 4.6x10-5. In Figure 1, Panel A, the curves are incorrect relative to the y axis. We regret "
            "the errors. Both the table and the figure have been corrected at"]
    d = _fake_review(tmp_path, monkeypatch, claim, [back], corrections=corr)
    prob = next(p["text"] for p in d["reporting_gaps"]["documented_problems"] if "correction changes" in p["text"])
    assert prob.startswith("A published correction changes the paper: In Table 2, the footnote symbol next to the P "
                           "Value column head should be deleted")
    assert prob.endswith("We regret the errors.") and "Genotype Score" not in prob
    assert "is a redraw and does not change this claim's numbers" in d["claims"][0]["notes"][0]


# 8) a "not found" number that another sentence of the paper holds is not shown as missing (the issue stays)
def test_number_elsewhere_in_the_paper_is_not_missing(tmp_path, monkeypatch):
    from paperaudit.model import AuditReport, Claim, ClaimAudit, ClaimType, Evidence, Verdict

    claim = "We genotyped 18 loci associated with diabetes in 2377 participants of the cohort."
    (tmp_path / "paper.md").write_text(
        f"# A study\n\n## Abstract\n\n{claim}\n\n## Results\n\n" + " ".join(f"Item {i} was recorded." for i in range(22))
        + " Characteristics of the 2377 subjects are shown in Table 1.\n", encoding="utf-8")
    issue = "Numbers not found in the cited evidence: 2377, 4.4"

    def fake_audit(doc, **kw):
        s = next(s for s in doc.sentences if s.text.startswith("We genotyped"))
        b = next(s for s in doc.sentences if "Characteristics" in s.text)
        a = ClaimAudit(Claim("c1", s.text, ClaimType.RESULT, [s.id], s.section), Verdict.PARTIAL, 0.5,
                       [Evidence(b.id, b.text, "supports", b.page)], "", issues=[issue])
        return AuditReport(doc.title, doc.source, "fake", [a])

    monkeypatch.setattr(dossier, "audit", fake_audit)
    d = review_paper(tmp_path, llm=None, run_code=False)
    c = d["claims"][0]
    assert issue in c["issues"] and c["found_elsewhere"] == ["2377"]
    missing = " ".join(m["text"] for m in d["reporting_gaps"]["missing_information"])
    assert "Numbers not found in the cited evidence: 4.4" in missing and "2377" not in missing
    assert "- issue: Numbers not found in the cited evidence: 4.4" in to_markdown(d)


# 9) counts rebuilt from rounded frequencies add up to their denominator
def test_allele_counts_add_up(tmp_path):
    from paperaudit.data import load_data
    from paperaudit.stats import data_checks

    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "t1.csv").write_text(
        "allele,familial_alzheimers_frequency,familial_alzheimers_chromosomes,study_controls_frequency,"
        "study_controls_chromosomes\nE2,0.04,166,0.10,182\nE3,0.44,166,0.73,182\nE4,0.52,166,0.16,182\n", encoding="utf-8")
    st = {s.term: s for s in data_checks(load_data(tmp_path), "p")}
    assert "7/166" in st["E2"].what and "19/182" in st["E2"].what
    assert "73/166" in st["E3"].what and "133/182" in st["E3"].what
    assert "86/166" in st["E4"].what and "30/182" in st["E4"].what
    assert st["E4"].rough == "alleles are not independent: two per person"


# 10) the collection never drops items of a list without saying how many
def test_collection_says_how_many_more(tmp_path):
    from paperaudit.collection import collection_markdown, summarize_collection

    d = _dossier([_claim(n, f"Unchecked finding number {n} of the screen.", "Cannot be assessed", evidence=[])
                  for n in range(1, 6)])
    d["paper_id"] = "04_Parsons"
    dossier.refresh_status(d)
    (tmp_path / "04_Parsons").mkdir()
    need = collection_markdown(summarize_collection([d], tmp_path)).split("## Further evidence needed")[1]
    assert "5 CANNOT BE ASSESSED" in need and need.count("CANNOT BE ASSESSED: Unchecked") == 4
    assert "… and 1 more CANNOT BE ASSESSED" in need


# 5th review: claims the tool could not check never raise the decision; a small count with what it counts is a figure;
# the text check is never empty
def test_unchecked_claims_do_not_make_a_major_revision():
    claims = [_claim(i, f"Claim number {i} about widgets.", "Cannot be assessed", evidence=[]) for i in range(1, 8)]
    claims += [_claim(8, "The rate was 0.50 in patients.")]
    d = _dossier(claims)
    dossier.refresh_status(d)
    rec = d["recommendation"]
    assert rec["decision"] != "Major revision"
    assert "a limit of the check, not a fault found in the paper" in rec["reason"]


def test_small_count_with_its_noun_is_a_figure():
    f = dossier._figures
    assert "18" in f("We genotyped SNPs at 18 loci in 2377 participants.")
    assert "18" in f("Table 2 lists 18 Single-Nucleotide Polymorphisms (SNPs).")
    assert not f("Results are in Table 3 and model 2.") and not f("We ran 10 iterations.")


def test_text_check_never_empty():
    c = _claim(1, "The rate was 0.50 in patients.", "Partially supported", status="VERIFIED",
               basis="statistics recomputed (rough check)",
               rationale=" ".join(dossier._PARTIAL_WHY))
    dossier._tidy_rationale(c)
    assert c["rationale"] == "Checked against the statistics recomputed (rough check) below."


def test_wrong_statistic_contradicts_only_the_claim_that_states_it():
    # one sentence split into two claims: the inputs (fine) and the Z that does not add up
    cite = "[p · paper.pdf · p. 3 · results · sentence p3.s60]"
    d = {"claims": [{"n": 5, "claim": "The allele frequency in 30 patients was 0.50 ± 0.06.", "stated_at": [cite]},
                    {"n": 6, "claim": "In 91 controls it was 0.16 ± 0.03 (Z = 2.44, P = 0.014).", "stated_at": [cite]}],
         "data_and_code_check": {"statistics": [{"kind": "two-estimates", "what": "Z", "consistent": False,
                                                 "severity": "major", "cite": cite, "reported": "Z = 2.44"}]}}
    assert list(dossier._stat_hits_of(d)) == [6]
    assert dossier._states_reported("P = .014 in all", "P = 0.014")
    assert not dossier._states_reported("P = 0.0145", "P = 0.014")
    assert dossier._states_reported("any claim", "")  # nothing published to compare: every claim of the sentence


def test_unfounded_model_issues_and_questions():
    from paperaudit.dossier import unfounded

    doc = Document("t", "p.pdf", [Sentence("p1.s1", "The cohort had 2377 participants.", 1, "abstract"),
                                  Sentence("p3.s4", "For 2377 of these participants follow-up was complete.", 3, "methods"),
                                  Sentence("p4.s2", "All IDH1 mutations were recurrent at codon 132.", 4, "results")])
    own = {"p1.s1"}
    assert unfounded("The figure 2377 appears only in the abstract sentence.", doc, own) == "found"
    assert unfounded("The passages do not use the word 'recurrent'.", doc, set()) == "found"
    assert unfounded("Claim 8: the passage renders the peptide as '3A4'; is this an OCR artifact?", doc) == "tool"
    assert unfounded("The largest NRI is 4.1%, which exceeds the 'at most 4%' of the claim.", doc) == "rounding"
    assert unfounded("Claim 4: P = 0.014 is called highly significant; please tone it down.", doc,
                     understated=True) == "understated"
    assert unfounded("Can you confirm that Table 2 has been corrected?", doc, question=True) == "correction"
    assert unfounded("Claim 2: which passages establish this?", doc, question=True) == "retrieval"
    # a real question about the paper stands
    assert unfounded("Claim 5: was the Z computed with another test, or is 2.44 a typographical error?", doc,
                     question=True) == ""
    assert unfounded("The largest NRI is 4.6%, which exceeds the 'at most 4%' of the claim.", doc) == ""


def test_correction_already_in_the_supplied_paper_and_supplementary_tables():
    from paperaudit.dossier import _already_in_paper, _ref_key, _ref_label
    from paperaudit.ingest import figure_refs

    doc = Document("t", "p.pdf", [Sentence("p3.s20", "rs864745 | JAZF1 | 7 | 1.10 | 4.6×10−5", 3, "results")])
    assert _already_in_paper("in the data for rs864745, the value should read 4.6×10−5.", doc) == "4.6×10−5 for rs864745"
    assert _already_in_paper("for rs111, the value should read 4.6×10−5.", doc) == ""  # another row
    assert _already_in_paper("the value should read 3.9×10−5.", doc) == ""
    assert figure_refs("In Supplementary Table 2, the columns were reversed; see Table 2") == {"table s2", "table 2"}
    assert _ref_label("table s2") == "supplementary table 2" and _ref_key("supplementary table 2") == "table s2"


def test_majority_and_table_percent_checks():
    from paperaudit.stats import table_percent_checks

    doc = Document("t", "p.pdf", [
        Sentence("p3.s31", "These alterations affected pathways in a majority of tumors (64%, 68%, and 50%, respectively).",
                 3, "results"),
        Sentence("p4.s14", "Table row — Table 2. Loci: rs7578597 | 17 (80.0) | 2 (0.8) | 372 (17.6) | 36 (14.1) | "
                           "1730 (81.6) | 217 (85.1)", 4, "results", Kind.TABLE),
        Sentence("p4.s15", "Table row — Table 2. Loci: rs1 | 161 (7.6) | 11 (4.3) | 802 (37.8) | 103 (40.4) | "
                           "1157 (54.6) | 141 (55.3)", 4, "results", Kind.TABLE)])
    st = {s.kind: s for s in text_checks(doc, "p", "paper.pdf")}
    assert not st["majority"].consistent and "50% is not more than half" in st["majority"].what
    bad = table_percent_checks(doc, "p", "paper.pdf")
    assert len(bad) == 1 and bad[0].what.startswith("17 (80.0): 17 is 0.8% of the column's")


def test_procedure_legends_are_not_claims():
    from paperaudit.claims import _not_a_finding

    assert _not_a_finding("CSF proteins were visualized by silver staining (Upper), or CSF ApoE was visualized by immunoblot.")
    assert not _not_a_finding("ApoE in CSF remained bound to the immobilized peptide after washing.")


def test_drop_capital_is_not_glued_to_a_sentence():
    from paperaudit.ingest import split_sentences

    out = split_sentences("CancerSEEK localized the cancer in a median of 83% of the patients. T")
    assert out == ["CancerSEEK localized the cancer in a median of 83% of the patients."]


def test_correction_that_swaps_column_labels():
    from paperaudit.dossier import _RELABEL, _SWAPPED_LABELS

    t = ("In Supplementary Table 2, for the worksheets labelled ‘Ex’ and ‘Mic’, the column labels ‘early.pathology.mean’ "
         "and ‘late. pathology.mean’ were inadvertently reversed under the heading.")
    assert _RELABEL.search(t)
    assert _SWAPPED_LABELS.search(t).group(1) == "‘early.pathology.mean’ and ‘late. pathology.mean’"
    assert not _RELABEL.search("In Table 2, the value for rs864745 should read 4.6×10−5.")


def test_extended_data_legend_is_a_legend():
    from paperaudit.ingest import _ED_CAPTION_RE

    assert _ED_CAPTION_RE.match("Extended Data Fig. 4 | Robustness of DEGs.")
    assert not _ED_CAPTION_RE.match("Extended analyses showed that")


def test_figure_check_reads_the_page_image(tmp_path):
    import fitz

    from paperaudit import figures
    from paperaudit.dossier import ClaimCheck, _figure_says

    pdf = tmp_path / "paper.pdf"
    d = fitz.open()
    d.new_page().insert_text((72, 72), "Fig. 2. Survival by group.")
    d.save(pdf)
    doc = Document("t", str(pdf), [Sentence("p1.s1", "Fig. 2. Survival by group.", 1, "results", Kind.CAPTION)])

    class Vision:
        vision = True

        def complete_json_images(self, system, user, images, max_tokens=1200):
            assert images and images[0][:4] == b"\x89PNG" and "Survival by group" in user
            return {"checks": [{"claim": 1, "verdict": "supports", "panel": "B", "seen": "survival 60% vs 40%"},
                               {"claim": 2, "verdict": "contradicts", "panel": "All", "seen": "the bars are equal"}]}

    c1 = ClaimCheck(1, "Survival was 60% vs 40% (Fig. 2).", "result", [], "Supported", "")
    c2 = ClaimCheck(2, "Group A did better (Figure 2).", "result", [], "Supported", "")
    assert figures.figure_checks(Vision(), pdf, doc, [c1, c2], "p", "paper.pdf") == 1
    assert c1.figure_checks[0]["cite"] == "[p · paper.pdf · p. 1 · Figure 2B (read from the image)]"
    assert c2.figure_checks[0]["figure"] == "Figure 2" and not c2.issues  # a differing reading never accuses
    assert _figure_says(c1.__dict__) == "supports" and _figure_says(c2.__dict__) == "contradicts"
    c1.figure_checks[0]["seen"] = "survival differs"  # the claim's own figures must be among what was read
    assert _figure_says(c1.__dict__) == ""
    assert figures.figure_checks(None, pdf, doc, [c1], "p", "paper.pdf") == 0  # no model that sees: nothing


def test_citecheck_table_cells_panel_letters_and_broken_columns(tmp_path):
    import fitz

    from paperaudit import citecheck

    pdf = tmp_path / "paper.pdf"
    d = fitz.open()
    pg = d.new_page()
    pg.insert_text((72, 72), "Overall survival (years) 3.8 1.1")
    pg.insert_text((72, 100), "without the genotype score (0.900) and did not improve with the score.")
    pg.insert_text((72, 130), "We observed that cells were overrepresented in many subpopulations; responses were")
    pg.insert_text((72, 145), "Gene-trait correlation Ex In Ast")
    pg.insert_text((72, 160), "distinct in neurons. Our data highlight myelination processes in the disease.")
    d.save(pdf)
    citecheck._pages.cache_clear()
    q = citecheck._quote_on_page
    assert q(tmp_path, "paper.pdf", 1, "Overall survival (years)&: 3.8", table=True) == 1
    assert q(tmp_path, "paper.pdf", 1, "Overall survival (years)&: 9.9", table=True) is None
    assert q(tmp_path, "paper.pdf", 1, "Bwithout the genotype score (0.900) and did not improve with the score.") == 1
    assert q(tmp_path, "paper.pdf", 1, "We observed that cells were overrepresented in many subpopulations; responses "
                                       "were distinct in neurons. Our data highlight myelination processes in the "
                                       "disease.") == 1
    assert q(tmp_path, "paper.pdf", 1, "We observed that cells were underrepresented in many subpopulations; responses "
                                       "were distinct in neurons.") is None
