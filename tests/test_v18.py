"""v18: the expert assessment (senior.py), the evidence viewer (evidence.py, html.py) and the first screen."""
import json
import re
from types import SimpleNamespace

import pymupdf

from paperaudit import senior
from paperaudit.evidence import Evidence, find_rects
from paperaudit.html import md_to_html
from paperaudit.llm import ModelRefused
from paperaudit.model import Document, Kind, Sentence


def _doc():
    ss = [Sentence(id="p1.s1", text="We enrolled 120 patients from two hospitals.", page=1, section="methods", kind=Kind.TEXT),
          Sentence(id="p1.s2", text="Treatment reduced mortality by 30% compared with placebo.", page=1, section="results",
                   kind=Kind.TEXT)]
    return Document(title="T", source="paper.pdf", sentences=ss, references=[])


class _Model:
    name = "anthropic:claude-opus-5-5"

    def __init__(self, answers):
        self.answers = list(answers)

    def complete_json(self, system, user, max_tokens=2048, retries=2):
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return a


GOOD = {"overall": "A small trial of 120 patients.",
        "conclusion": {"follows": "partly", "text": "Only one site design.", "sid": "p1.s1",
                       "quote": "We enrolled 120 patients from two hospitals"},
        "major": [{"text": "No blinding is described.", "sid": "p1.s2", "quote": "Treatment reduced mortality by 30%"},
                  {"text": "The quote is not in the sentence.", "sid": "p1.s2", "quote": "mortality fell sharply in every group"},
                  {"text": "Only 45% were followed up.", "sid": "p1.s1", "quote": "We enrolled 120 patients from two"},
                  {"text": "The tool retrieved too few passages.", "sid": "p1.s1", "quote": "We enrolled 120 patients from two"}],
        "minor": [], "strengths": [{"text": "Placebo-controlled.", "sid": "p1.s2", "quote": "compared with placebo"}]}


def test_expert_points_are_grounded_and_numbers_checked():
    d = {"title": "T", "claims": [], "reporting_gaps": {}, "data_and_code_check": {}}
    x = senior.senior_review(SimpleNamespace(referee=_Model([GOOD])), _doc(), d, "pid", "paper.pdf")
    assert [p["text"] for p in x["major"]] == ["No blinding is described."]  # wrong quote, invented 45 %, the tool
    assert x["dropped"] == 3 and x["conclusion"]["follows"] == "partly"
    assert x["major"][0]["cite"].endswith("sentence p1.s2]") and x["strengths"]  # "compared with placebo" is 21 chars
    assert x["by"] == "claude-opus-5-5"


def test_expert_retries_a_refusal_then_uses_the_main_model():
    main = _Model([GOOD])
    main.name = "anthropic:claude-haiku-5-5"
    ref = _Model([ModelRefused("x"), ModelRefused("x")])
    llm = SimpleNamespace(referee=ref, complete_json=main.complete_json, name=main.name)
    x = senior.senior_review(llm, _doc(), {"title": "T", "claims": []}, "pid", "paper.pdf")
    assert x and x["by"] == "claude-haiku-5-5"


def test_expert_conclusion_moves_minor_to_major_revision():
    from paperaudit import dossier

    d = {"paper_id": "p", "title": "t", "claims": [{"n": 1, "claim": "Treatment reduced mortality.", "verdict": "Supported",
                                                     "stated_at": ["[p · paper.pdf · p. 1 · results · sentence p1.s2]"],
                                                     "evidence": [], "data": [], "issues": []}],
         "reporting_gaps": {"documented_problems": [], "missing_information": []}, "key_findings": [],
         "data_and_code_check": {"statistics": []}, "recommendation": {}, "stats": {}}
    dossier.refresh_status(d)
    before = d["recommendation"]["decision"]
    d["expert"] = {"conclusion": {"follows": "partly"}, "major": [{}, {}]}
    dossier.refresh_status(d)
    assert before in ("Accept", "Minor revision") and d["recommendation"]["decision"] == "Major revision"
    assert "follow only in part" in d["recommendation"]["reason"]


def test_find_rects_marks_the_sentence_on_the_page(tmp_path):
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 100), "Background text that is not cited at all here.")
    page.insert_text((72, 140), "The allele frequency was 0.50 in patients")
    page.insert_text((72, 154), "versus 0.16 in controls.")
    rects = find_rects(page, "The allele frequency was 0.50 in patients versus 0.16 in controls.")
    assert len(rects) == 2 and all(r[1] > 110 / page.rect.height for r in rects)
    assert find_rects(page, "a sentence that is nowhere on this page at all") == []


def test_dossier_html_links_citations_to_page_and_data(tmp_path):
    folder = tmp_path / "paper"
    (folder / "data").mkdir(parents=True)
    pdf = pymupdf.open()
    pdf.new_page().insert_text((72, 100), "Survival was longer with treatment.")
    pdf.save(folder / "paper.pdf")
    (folder / "data" / "t.csv").write_text("group,survival\ntreated,3.8\ncontrol,1.1\n", encoding="utf-8")
    md = ("# Review dossier — x\n\n> **Recommendation: Accept**\n>\n> 1. Key point [x · paper.pdf · p. 1 · results · sentence p1.s1]\n\n"
          "## Summary\n\nok\n\n## Evidence check\n\n"
          "- supports: “Survival was longer with treatment” [x · paper.pdf · p. 1 · results · sentence p1.s1]\n"
          "- data: [x · data/t.csv, row 2 (treated), column 'survival']\n")
    ev = Evidence(folder, tmp_path / "out", None, "paper.pdf")
    page = md_to_html(ev.annotate(md), "x", evidence=ev.items, fold=("Summary",))
    assert page.count('class="cite" href="#"') == 3 and (tmp_path / "out" / "evidence" / "paper_p1.jpg").exists()
    items = json.loads(re.search(r"application/json>(.*?)</script>", page, re.S).group(1))
    assert items[1]["kind"] == "page" and items[1]["rects"]
    assert items[2]["kind"] == "table" and "class=hl>3.8" in items[2]["html"]
    assert "<div class=front>" in page and "<details open><summary><h2>Summary" in page
    assert "<details><summary><h2>Evidence check" in page


def test_printed_outputs_are_evidence(tmp_path):
    """A notebook's stored outputs and an R log are read as printed results: a claim's number is found on the
    line that names it, the citation is re-read from the file, and printed output never anchors a contradiction."""
    import json
    from pathlib import Path

    from paperaudit.citecheck import _check_data
    from paperaudit.data import find_conflicts, find_support, load_data

    nb = {"cells": [{"cell_type": "code", "source": "print(...)", "outputs": [
        {"output_type": "stream", "text": ["Total training relationships in database: 695045\n",
                                           "Subset with identified gender: 531639 (76.5%)\n"]}]},
        {"cell_type": "code", "outputs": [{"output_type": "execute_result",
                                           "data": {"text/plain": ["<Figure size 720x216 with 2 Axes>"]}}]}]}
    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "analysis.ipynb").write_text(json.dumps(nb), encoding="utf-8")
    (tmp_path / "model.log").write_text("Call:\nglm(y ~ x)\nArea under the ROC curve: 0.912\n", encoding="utf-8")
    b = load_data(tmp_path)
    s = "Of 695,045 training relationships in the database, 531,639 (76.5%) had an identified gender."
    got = {x: f for x, f in find_support(s, b)}
    assert set(got) == {"695,045", "531,639", "76.5%"}
    for x, f in got.items():
        assert "analysis.ipynb [cell 1 output]" in f.where
        assert _check_data(Path(tmp_path), f"[p · {f.where}]", x, "cell") is True
    auc = find_support("The model reached an area under the ROC curve of 0.912.", b)
    assert auc and "model.log" in auc[0][1].where
    assert find_support("The model reached an accuracy of 0.912 on 12 patients.", b) == []   # no naming words
    assert find_conflicts("An area under the ROC curve of 0.915 and 0.912 in training.", b) == []
    assert not any("Figure size" in t.rows[0][0] for t in b.tables)


def test_quote_across_page_break(tmp_path):
    """A sentence whose first words end one page and the rest open the next is found; two real fragments
    stitched from far apart are not."""
    import pymupdf

    from paperaudit.citecheck import _pages, _quote_on_page

    d = pymupdf.open()
    p1 = d.new_page()
    p1.insert_text((50, 80), "Results were robust in every cohort we examined.")
    for k in range(40):  # a full page of other text between that sentence and the foot of the page
        p1.insert_text((50, 100 + 14 * k), f"Filler line {k} describing the sampling design and the cohort recruitment.")
    p1.insert_text((50, 700), "Thus, lifestyle")
    p2 = d.new_page()
    p2.insert_text((50, 60), "PLOS ONE | header 9 / 12")
    p2.insert_text((50, 90), "modifications including weight management are crucial in preventing disease.")
    p2.insert_text((50, 600), "An unrelated closing sentence about funding sources.")
    d.save(str(tmp_path / "paper.pdf"))
    _pages.cache_clear()
    q = "Thus, lifestyle modifications including weight management are crucial in preventing disease."
    assert _quote_on_page(tmp_path, "paper.pdf", 1, q) == 1
    fake = "Results were robust in every cohort we examined, an unrelated closing sentence about funding sources."
    assert _quote_on_page(tmp_path, "paper.pdf", 1, fake) is None
