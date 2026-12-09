"""Regression tests on a synthetic paper with planted problems.

Run:  python -m pytest -q
"""

from pathlib import Path

import pytest

from paperaudit import audit
from paperaudit.ingest import load, split_sentences
from paperaudit.model import Kind, Verdict
from paperaudit.retrieve import numbers
from paperaudit.verify import ground_quote

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module", params=["sample_paper.md", "sample_paper.pdf"])
def doc(request):
    p = FIX / request.param
    if not p.exists():
        pytest.skip(f"{p.name} missing (run tests/make_pdf.py)")
    return load(p)


def test_sections_and_order(doc):
    secs = doc.sections()
    for s in ("abstract", "introduction", "methods", "results", "discussion", "conclusion"):
        assert s in secs
    assert secs.index("methods") < secs.index("results") < secs.index("discussion")


def test_table_rows_and_caption(doc):
    rows = [s for s in doc.sentences if s.kind == Kind.TABLE]
    assert len(rows) == 2 and all(s.section == "results" for s in rows)
    assert any("71.1" in s.text for s in rows)
    assert any(s.kind == Kind.CAPTION and s.text.startswith("Table 1") for s in doc.sentences)


def test_references_linked(doc):
    assert len(doc.references) == 4
    s = next(s for s in doc.sentences if "randomized trial" in s.text)
    assert s.citations == ["ref4"]


def test_planted_problems_rules(doc):
    rep = audit(doc, llm="none")
    by_text = {a.claim.text: a for a in rep.audits}

    def find(fragment):
        return next(a for t, a in by_text.items() if fragment in t)

    assert find("18.5% higher").verdict == Verdict.SUPPORTED
    assert find("fatigue by 30%").verdict == Verdict.CONTRADICTED
    overclaim = find("prove that daily walking causes")
    assert overclaim.verdict != Verdict.SUPPORTED
    assert any("observational" in i for i in overclaim.issues)
    assert find("randomized trial").verdict == Verdict.EXTERNAL
    # every quote is verbatim text of the sentence it points to
    for a in rep.audits:
        for e in a.evidence:
            assert e.quote in doc.get(e.sentence_id).text


def test_sentence_splitter_keeps_abbreviations():
    s = split_sentences("Smith et al. reported a value of 3.5 mg (Fig. 2). The effect was large, i.e. 40% more.")
    assert len(s) == 2


def test_numbers():
    assert numbers("7,000 steps, 18.5% and p = 0.003 [4]") == {"7000", "18.5", "0.003"}
    assert "2019" not in numbers("published in 2019")


def test_grounding_rejects_invented_quotes():
    from paperaudit.model import Sentence
    s = Sentence("p1.s1", "The high-step group had a mean score of 71.1.", 1, "results")
    q = ground_quote("mean score of 71.1", s)
    assert q and "71.1" in q and q in s.text
    assert ground_quote("walking cures insomnia in every adult", s) is None


# ---------------------------------------------------------------- regressions found on real papers

from paperaudit.ingest import (author_year_citations, block_kind, canonical_section, first_author_key,  # noqa: E402
                               next_section, parse_references)


def test_author_year_citation_styles():
    s = "as shown before [Shao et al., 2025] and by Morrison et al. [2026], cf. Kuleshov et al. (2018)."
    found = author_year_citations(s)
    assert "Shao 2025" in found and "Morrison 2026" in found and "Kuleshov 2018" in found


def test_first_author_key_formats():
    assert first_author_key("Smith J, Doe A (2019) A title. J Sci 1:2.") == ("smith", "2019")
    assert first_author_key("Bröcker, J. & Smith, L. A. (2007), 'Reliability'") == ("bröcker", "2007")
    assert first_author_key("Marah Abdin, Jyoti Aneja. Phi-4. arXiv 2024.") == ("abdin", "2024")


def test_unnumbered_bibliography_grouped_by_layout():
    chunks = [((50, 100, 300, 110), "Abdin, M. and Aneja, J. A long title that wraps"),
              ((60, 111, 300, 121), "onto a second, indented line. arXiv, 2024."),
              ((50, 125, 300, 135), "Zhang, Y. Another paper. Nature 600, 1-5, 2021.")]
    refs = parse_references(chunks)
    assert len(refs) == 2 and refs[0].label == "Abdin 2024"


def test_structured_abstract_stays_abstract():
    assert next_section("Methods", "abstract", 120) == "abstract"
    assert next_section("Conclusions", "abstract", 200) == "abstract"
    assert next_section("Introduction", "abstract", 200) == "introduction"
    assert next_section("2 Methods", "abstract", 200) == "methods"
    assert next_section("Author summary", "introduction", 0) == "abstract"


def test_section_names_beyond_imrad():
    assert canonical_section("Simulation study", "x") == "results"
    assert canonical_section("Data availability", "references") == "acknowledgments"
    assert canonical_section("Maintenance of cultures", "methods") == "methods"


def test_equations_and_metadata_are_not_prose():
    assert block_kind("Δ𝐵(𝐵−𝐵res) (𝐵−𝐵res)2 + Δ𝐵2 . (1)", ["Δ𝐵(𝐵−𝐵res)"]) == Kind.FRAGMENT
    assert block_kind("Citation: Grone BP et al. (2016) Epilepsy in zebrafish. PLoS ONE 11(3).", ["x"]) == Kind.FRAGMENT
    assert block_kind("Hypergraph Learning", ["Hypergraph Learning"]) == Kind.HEADING
    assert block_kind("We recruited 412 adults from two clinics between 2019 and 2021.", ["We recruited"]) == Kind.TEXT


def test_title_lines_and_unknown_sections():
    assert next_section("Model-Agnostic Data Splitting: An Application to", "front matter", 0) == "front matter"
    assert next_section("3 Frame dependence of intra-period eigenvalues", "introduction", 0) == "body"
    assert next_section("1.1 Motivation", "introduction", 0) == "introduction"


def test_absolute_wording_is_never_dropped_as_future_work():
    from paperaudit.claims import _not_a_finding
    assert _not_a_finding("Future research can inform referral pathways.")
    assert not _not_a_finding("Understanding these processes will always inform future research.")


def test_broken_sentences_are_joined():
    from paperaudit.ingest import join_broken_sentences
    from paperaudit.model import Sentence
    ss = [Sentence("p1.s1", "Using a debiasing technique, we establish the consis-", 1, "abstract"),
          Sentence("p1.s2", "arXiv:2611.09432v1 [stat.ME] 6 Nov 2026", 1, "abstract", Kind.HEADING),
          Sentence("p1.s3", "tency of both components.", 1, "abstract"),
          Sentence("p1.s4", "A new sentence starts here.", 1, "abstract")]
    out = join_broken_sentences(ss)
    assert out[0].text == "Using a debiasing technique, we establish the consistency of both components."
    assert [s.id for s in out] == ["p1.s1", "p1.s2", "p1.s4"]


def test_data_facts_checks_and_recompute(tmp_path):
    from paperaudit.analysis import run_code, safe
    from paperaudit.data import find_support, load_data

    d = tmp_path / "data"
    d.mkdir()
    (d / "genes.csv").write_text("gene,mutated_count,mutated_pct\nTP53,37/105,35\nIDH1,18/149,40\n", encoding="utf-8")
    (d / "alleles.csv").write_text("allele,case_frequency,case_chromosomes\nE2,0.04,166\nE3,0.44,166\nE4,0.52,166\n",
                                   encoding="utf-8")
    b = load_data(tmp_path)
    bad = [c for c in b.checks if not c.ok]
    assert any("18/149" in c.what for c in bad)            # 12.1% is not the 40 written next to it
    assert any("37/105" in c.what and c.ok for c in b.checks)
    assert any("adds up to 1" in c.what and c.ok for c in b.checks)
    hits = find_support("TP53 was mutated in 35% of tumors", b)
    assert hits and "TP53" in hits[0][1].where
    assert not find_support("The cohort had 35% smokers", b)  # same number, unrelated row: not evidence
    t = [x for x in b.tables if "genes" in x.id]
    assert run_code(f'RESULT = len(TABLES["{t[0].id}"]["rows"])', t)[0] == 2.0
    assert safe("import os") and safe("RESULT = open('f').read()") and safe("x = ().__class__")


def test_no_control_characters_in_source():
    """A regex written as "\b" through a shell heredoc once became a backspace and silently broke matching."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for p in list((root / "paperaudit").glob("*.py")) + [root / "review.py"]:
        text = p.read_text(encoding="utf-8")
        assert not any(ord(ch) < 32 and ch not in "\n\r\t" for ch in text), p.name


def test_review_command_end_to_end(tmp_path):
    """One command over a tiny collection: every section of the dossier, and a contradicted number caught."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    paper = tmp_path / "col" / "01_toy"
    (paper / "data").mkdir(parents=True)
    (paper / "paper.md").write_text(
        "# A toy trial of drug X\n\n## Abstract\n\n"
        "In 400 patients, drug X lowered systolic pressure. The response rate was 0.62 in the treated group "
        "and 0.41 in the placebo group (P = 0.003).\n\n"
        "## Results\n\nThe response rate was 0.52 in the treated group and 0.41 in the placebo group.\n",
        encoding="utf-8")
    (paper / "data" / "response.csv").write_text(
        "group,patients,response_rate\ntreated group,200,0.52\nplacebo group,200,0.41\n", encoding="utf-8")
    out = tmp_path / "out"
    r = subprocess.run([sys.executable, str(root / "review.py"), str(tmp_path / "col"), "--out", str(out),
                        "--llm", "none"], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    md = (out / "01_toy" / "dossier.md").read_text(encoding="utf-8")
    for h in ("## Summary", "## Main claims", "## Evidence check", "## Data and code check", "## Reporting gaps",
              "## Questions for the authors", "## Recommendation"):
        assert h in md
    d = json.loads((out / "01_toy" / "dossier.json").read_text(encoding="utf-8"))
    bad = [c for c in d["claims"] if "0.62" in c["claim"]]
    assert bad and bad[0]["verdict"] == "Not supported"
    assert (out / "collection_summary.md").exists() and (out / "run_details.json").exists()


def test_collection_shared_data_and_conflict(tmp_path):
    """Two papers on the same cohort (accession named in each README) with opposite findings on the same gene."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    col = tmp_path / "col"
    texts = {
        "01_a": "In the Framingham Offspring Study, carriers of TCF7L2 had a higher risk of type 2 diabetes "
                "(odds ratio 1.45, 95% CI 1.20 to 1.75).",
        "02_b": "In the Framingham Offspring Study, carriers of TCF7L2 had a lower risk of type 2 diabetes "
                "(odds ratio 0.71, 95% CI 0.60 to 0.85).",
    }
    for name, finding in texts.items():
        (col / name).mkdir(parents=True)
        (col / name / "paper.md").write_text(f"# Paper {name}\n\n## Abstract\n\n{finding} We studied 2377 participants.\n\n"
                                             f"## Results\n\n{finding}\n", encoding="utf-8")
        (col / name / "README.md").write_text(f"# Paper {name}\n\n- Data: dbGaP phs000007.v33.p14 (controlled access).\n",
                                              encoding="utf-8")
    out = tmp_path / "out"
    r = subprocess.run([sys.executable, str(root / "review.py"), str(col), "--out", str(out), "--llm", "none"],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    s = json.loads((out / "collection_summary.json").read_text(encoding="utf-8"))
    assert any(x["dataset"] == "phs000007" for x in s["shared_data"])
    assert any(c["topic"] == "TCF7L2" and "conflict" in c["relation"] for c in s["findings_compared"])
    md = (out / "collection_summary.md").read_text(encoding="utf-8")
    assert "not independent confirmations" in md
