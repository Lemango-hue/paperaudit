"""The part-by-part look over the whole paper (paperaudit/fullpaper.py): what it accepts as evidence."""
from paperaudit.dossier import CIRCULAR, _status
from paperaudit.fullpaper import apply, targets_of
from paperaudit.model import Document, Kind, Sentence


def _doc():
    return Document(title="t", source="p.pdf", sentences=[
        Sentence("p1.s1", "Abstract: unpaid workers earned 4.2% less.", 1, "abstract"),
        Sentence("p5.s3", "Unpaid workers earned 4.2% less three years later (P = 0.01).", 5, "results"),
        Sentence("p5.s4", "Women held 58.0% of unpaid positions.", 5, "results"),
        Sentence("p9.s1", "Unpaid work clearly lowers later earnings by 4.2%.", 9, "discussion"),
    ])


def _claim():
    return {"n": 1, "claim": "Unpaid workers earned 4.2% less, and women held 58.0% of unpaid positions.",
            "stated_at": ["[x · p.pdf · p. 1 · abstract · sentence p1.s1]"], "status": "CANNOT BE ASSESSED",
            "status_detail": CIRCULAR, "verdict": "Supported", "evidence": []}


def test_every_part_shown_is_verified():
    c = _claim()
    ans = {"claims": [{"n": 1, "parts": [{"part": "earned 4.2% less", "sentences": ["p5.s3"]},
                                         {"part": "women held 58.0%", "sentences": ["p5.s4"]}]}]}
    assert targets_of([c], CIRCULAR) == [1]
    apply(ans, _doc(), [c], "x", "p.pdf", [1])
    assert c["fullpaper"] == "all" and _status(c)[0] == "VERIFIED"


def test_own_sentence_discussion_and_missing_figures_do_not_count():
    c = _claim()
    ans = [{"n": 1, "parts": [{"part": "earned 4.2% less", "sentences": ["p1.s1", "p9.s1"]},   # own + discussion
                              {"part": "women held 58.0%", "sentences": ["p5.s3"]}]}]           # 58.0 not in it
    apply(ans, _doc(), [c], "x", "p.pdf", [1])
    assert c["fullpaper"] == "none" and _status(c)[0] == "CANNOT BE ASSESSED"


def test_some_parts_shown_is_verified_in_part_and_names_the_missing_part():
    c = _claim()
    ans = {"claims": [{"n": 1, "parts": [{"part": "earned 4.2% less", "sentences": ["p5.s3"]},
                                         {"part": "women held 58.0%", "sentences": []}]}]}
    apply(ans, _doc(), [c], "x", "p.pdf", [1])
    status, _, detail = _status(c)
    assert c["fullpaper"] == "some" and status == "CANNOT BE ASSESSED" and "women held 58.0%" in detail


def test_retracted_paper_is_rejected(tmp_path):
    """A paper whose first page says RETRACTED is recommended for rejection and the dossier says why."""
    import fitz

    from paperaudit.dossier import review_paper

    pdf = tmp_path / "p" / "paper.pdf"
    pdf.parent.mkdir()
    d = fitz.open()
    pg = d.new_page()
    pg.insert_text((72, 72), "RETRACTED: A study of something", fontsize=16)
    pg.insert_text((72, 120), "Results. The treatment reduced the outcome by 20% (P = 0.01).", fontsize=10)
    d.save(pdf)
    out = review_paper(pdf.parent, llm=None)
    assert out["retracted"] is True and out["recommendation"]["decision"] == "Reject"
    assert any("retracted" in p["text"] for p in out["reporting_gaps"]["documented_problems"])
