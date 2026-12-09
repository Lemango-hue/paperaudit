"""v20: the authors' code is run and compared with the methods; every claim left unassessed says why."""

import json
from pathlib import Path

import pytest

from paperaudit import runcode
from paperaudit.claims import _not_a_finding, _truncated


def test_background_recommendations_and_cut_sentences_are_not_findings():
    assert _not_a_finding("It is well known that vaccination programs succeed if they reach a coverage of 70%.")
    assert _not_a_finding("Normative modeling is an increasingly popular method for characterizing cohorts.")
    assert _not_a_finding("Continuous medical education and tailored guidelines are recommended.")
    assert not _not_a_finding("We found that 47% of patients had hypertension.")
    assert not _not_a_finding("CancerSEEK detected 70% of the eight cancer types.")
    assert _truncated("Smaller sub-populations have higher probabilities for elimination at the")
    assert not _truncated("Smaller sub-populations have higher probabilities for elimination.")


def test_script_inputs_and_missing_inputs(tmp_path):
    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "a.R").write_text('x <- read.csv("paramCombos.csv")\nwrite.csv(x, "out.csv")\n'
                                           'png("figure_1.tiff")\nf <- sprintf("%s_M%d.txt", a, b)\n',
                                           encoding="utf-8")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "out.csv").write_text("a\n1\n", encoding="utf-8")
    assert runcode.missing_inputs(tmp_path) == ["paramCombos.csv"]  # not out.csv (it is there), not images or patterns
    assert runcode.r_dependencies(tmp_path / "code" / "a.R") == set()
    (tmp_path / "code" / "b.R").write_text("library(ggplot2)\nrequire('plyr')\nx <- dplyr::filter(d)\n# library(no)\n"
                                           "library(stats)\n", encoding="utf-8")
    assert runcode.r_dependencies(tmp_path / "code" / "b.R") == {"ggplot2", "plyr", "dplyr"}


def test_python_script_runs_and_its_output_is_evidence(tmp_path):
    from paperaudit.citecheck import _check_data
    from paperaudit.data import find_support, load_data

    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "analysis.py").write_text("print('Median homophily across fields: 0.2052')\n", encoding="utf-8")
    entries = runcode.run_folder(tmp_path)
    assert entries[0]["status"] == "ran" and entries[0]["output"] == "ran/code_analysis.py.out"
    b = load_data(tmp_path)
    got = find_support("The median homophily across fields was 20.52%.", b)
    assert got and "ran/code_analysis.py.out" in got[0][1].where
    assert _check_data(Path(tmp_path), f"[p · {got[0][1].where}]", got[0][0], "cell") is True
    assert json.loads((tmp_path / "ran" / "RUN.json").read_text())[0]["file"] == "code/analysis.py"


def test_a_failing_script_says_what_it_lacks(tmp_path):
    (tmp_path / "s.py").write_text("import nonexistent_module_xyz\n", encoding="utf-8")
    (tmp_path / "t.py").write_text("open('missing_input.csv').read()\n", encoding="utf-8")
    by = {e["file"]: e for e in runcode.run_folder(tmp_path)}
    assert "nonexistent_module_xyz" in by["s.py"]["detail"]
    assert "missing_input.csv" in by["t.py"]["detail"]


@pytest.mark.skipif(runcode.rscript() is None, reason="R is not installed")
def test_r_scripts_run_with_setwd_neutralised(tmp_path):
    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "m.R").write_text('setwd("C:/Users/someone/project")\nrm(list = ls())\n'
                                           'x <- c(1, 2, 3, 4)\ncat("Mean value:", mean(x), "\\n")\n', encoding="utf-8")
    e = runcode.run_folder(tmp_path)[0]
    assert e["status"] == "ran", e
    assert "Mean value: 2.5" in (tmp_path / e["output"]).read_text(encoding="utf-8")


def test_code_points_must_be_found_in_paper_and_code():
    from paperaudit.codecheck import _grounded
    from paperaudit.ingest import Kind, Sentence

    s = Sentence(id="p4.s2", text="Groups were compared with a two-sided t-test after log transformation.",
                 page=4, section="methods", kind=Kind.TEXT)
    lines = {"code/a.R": ["d <- read.csv('x.csv')", "wilcox.test(y ~ g, data = d)"]}
    ok = {"what": "The code uses a Wilcoxon test, the paper a t-test.", "sid": "p4.s2",
          "paper_quote": "compared with a two-sided t-test", "file": "a.R", "line": 2,
          "code_quote": "wilcox.test(y ~ g, data = d)"}
    g = _grounded(ok, {"p4.s2": s}, lines)
    assert g and g["file"] == "code/a.R" and g["line"] == 2
    assert _grounded({**ok, "code_quote": "t.test(y ~ g)"}, {"p4.s2": s}, lines) is None
    assert _grounded({**ok, "paper_quote": "compared with a one-sided Fisher test"}, {"p4.s2": s}, lines) is None
    assert _grounded({**ok, "line": 40}, {"p4.s2": s}, lines)["line"] == 2  # the real line of that text


def test_unassessed_claims_say_why():
    from paperaudit.dossier import why_not_assessed

    d = {"data_and_code_check": {"tables_read": [], "fetched": [
        {"kind": "dbgap", "key": "phs000007", "error": "controlled access (dbGaP): needs an approved data-access request",
         "files": []}], "recomputations": [], "code": []}, "reporting_gaps": {"missing_information": []}}
    c = {"n": 1, "claim": "The score predicted 2377 new cases with a C statistic of 0.534.", "type": "result",
         "status": "CANNOT BE ASSESSED", "status_detail": "", "issues": [], "data": []}
    why = why_not_assessed(c, d)
    assert "not in the folder" in why and "dbGaP" in why
    c2 = {**c, "claim": "These findings suggest that the mechanism may involve microglia.", "type": "interpretation"}
    assert "interpretation" in why_not_assessed(c2, d)
