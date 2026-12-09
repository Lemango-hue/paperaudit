"""Which folders of a collection are papers, and that every one of them gets a dossier.

Run:  python -m pytest -q tests/test_folders.py
"""

import json
import shutil
import sys
from pathlib import Path

import pymupdf as fitz
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import review  # noqa: E402


def make_pdf(path: Path, text: str = "A trial of drug X. The response rate was 0.52 in 200 patients.") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    page.insert_textbox(fitz.Rect(50, 50, 562, 742), text, fontsize=11, fontname="helv")
    doc.save(path)
    doc.close()
    return path


def make_paper(folder: Path) -> Path:
    make_pdf(folder / "paper.pdf")
    (folder / "data").mkdir(parents=True, exist_ok=True)
    (folder / "data" / "response.csv").write_text("group,patients,response_rate\ntreated,200,0.52\n", encoding="utf-8")
    return folder


def names(folders):
    return [f.name for f in folders]


def test_folder_without_pdf_still_gets_a_dossier(tmp_path):
    """A folder whose article cannot be read (.docx, .html) still gets a dossier; an empty one does not."""
    col = tmp_path / "col"
    make_paper(col / "01_ok")
    (col / "02_nopdf" / "data").mkdir(parents=True)
    (col / "02_nopdf" / "data" / "table.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (col / "02_nopdf" / "manuscript.docx").write_bytes(b"PK\x03\x04 not really a docx")
    (col / "03_html").mkdir(parents=True)
    (col / "03_html" / "article.html").write_text("<html><body>x</body></html>", encoding="utf-8")
    (col / "04_empty").mkdir(parents=True)
    (col / ".hidden").mkdir()
    (col / "_scratch").mkdir()
    root, folders = review.paper_folders(col)
    assert root == col and names(folders) == ["01_ok", "02_nopdf", "03_html"]

    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    for name in ("01_ok", "02_nopdf", "03_html"):
        for ext in ("md", "json", "html"):
            assert (out / name / f"dossier.{ext}").exists(), (name, ext)
    for name in ("02_nopdf", "03_html"):
        d = json.loads((out / name / "dossier.json").read_text(encoding="utf-8"))
        assert d["claims"] == [] and review.NO_PAPER in d["summary"]
        assert review.NO_PAPER in (out / name / "dossier.md").read_text(encoding="utf-8")
    det = json.loads((out / "run_details.json").read_text(encoding="utf-8"))
    assert det["papers"] == 3 and det["papers_without_readable_file"] == ["02_nopdf", "03_html"]
    assert not (out / "04_empty").exists()
    for k in ("started_at", "python", "platform", "cpu", "cpu_count"):
        assert k in det
    assert "rules" in det["pass_seconds"]
    assert not (out / ".hidden").exists() and not (out / "_scratch").exists()


def test_wrapper_folder_is_descended(tmp_path):
    wrap = tmp_path / "download" / "Hackathon_Papers"
    for name in ("01_a", "02_b", "03_c"):
        make_paper(wrap / name)
    (wrap / "README.md").write_text("# The collection\n", encoding="utf-8")
    (wrap / "sources.csv").write_text("file,material_type,source_url,description\n", encoding="utf-8")
    root, folders = review.paper_folders(tmp_path / "download")
    assert root == wrap and names(folders) == ["01_a", "02_b", "03_c"]


def test_single_paper_collection_is_not_a_wrapper(tmp_path):
    col = tmp_path / "col"
    paper = make_paper(col / "01_only")
    make_pdf(paper / "supplements" / "supplement_1.pdf", "Supplementary table S1.")
    root, folders = review.paper_folders(col)
    assert root == col and names(folders) == ["01_only"]

    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert sorted(p.name for p in out.iterdir() if p.is_dir()) == ["01_only"]


def test_single_paper_without_pdf_is_not_a_wrapper(tmp_path):
    col = tmp_path / "col"
    (col / "01_only" / "data").mkdir(parents=True)
    (col / "01_only" / "data" / "t.csv").write_text("a\n1\n", encoding="utf-8")
    make_pdf(col / "01_only" / "supplements" / "s1.pdf", "Supplementary table S1.")
    root, folders = review.paper_folders(col)
    assert root == col and names(folders) == ["01_only"]


def test_status_counts_from_dossiers(tmp_path):
    folders = [tmp_path / "src" / n for n in ("01_a", "02_b", "03_missing")]
    claims = {"01_a": [{"status": "VERIFIED"}, {"status": "CONTRADICTED"}], "02_b": [{"status": "VERIFIED"}, {}]}
    for n, cs in claims.items():
        (tmp_path / "out" / n).mkdir(parents=True)
        (tmp_path / "out" / n / "dossier.json").write_text(json.dumps({"claims": cs}), encoding="utf-8")
    sc = review.status_counts(tmp_path / "out", folders)
    assert sc == {"VERIFIED": 2, "CONTRADICTED": 1, "CANNOT BE ASSESSED": 0}
    (tmp_path / "out" / "01_a" / "dossier.json").write_text(json.dumps({"claims": [{"verdict": "Supported"}]}),
                                                           encoding="utf-8")
    (tmp_path / "out" / "02_b" / "dossier.json").write_text("{}", encoding="utf-8")
    assert review.status_counts(tmp_path / "out", folders) == {}


def test_paper_folder_given_directly(tmp_path):
    paper = make_paper(tmp_path / "01_only")
    root, folders = review.paper_folders(paper)
    assert names(folders) == ["01_only"]


def test_bare_pdfs_beside_a_data_folder_are_each_a_paper(tmp_path):
    """root/{strittmatter1993.pdf, parsons2008.pdf, data/}: two papers (as v12), data/ is no paper of its own;
    with only one paper PDF (plus a supplement) the folder is still one paper."""
    col = tmp_path / "loose"
    make_pdf(col / "strittmatter1993.pdf")
    make_pdf(col / "parsons2008.pdf", "A cohort of 149 patients. 18/149 = 12.0% carried the allele.")
    (col / "data").mkdir()
    (col / "data" / "table_1.csv").write_text("group,n\ncases,30\n", encoding="utf-8")
    root, folders = review.paper_folders(col)
    assert names(folders) == ["parsons2008", "strittmatter1993"]
    assert all((f / "paper.pdf").exists() for f in folders)
    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert sorted(p.name for p in out.iterdir() if p.is_dir()) == ["parsons2008", "strittmatter1993"]

    one = tmp_path / "one"
    make_pdf(one / "strittmatter1993.pdf")
    make_pdf(one / "strittmatter1993_supplementary.pdf", "Supplementary table S1.")
    (one / "data").mkdir()
    root, folders = review.paper_folders(one)
    assert root == one.parent and names(folders) == ["one"]


def test_one_paper_folder_with_odd_parts_and_an_earlier_out(tmp_path, monkeypatch):
    """paper.pdf + raw_data/ + source_data/ + 'Supplementary Materials'/ + extended_data/: one paper, also on a
    second run, when the default out/ of the first run sits inside it."""
    paper = make_paper(tmp_path / "onepaper")
    for part in ("raw_data", "source_data", "Supplementary Materials", "extended_data", "processed", "SI"):
        (paper / part).mkdir()
        (paper / part / "x.csv").write_text("a\n1\n", encoding="utf-8")
    make_pdf(paper / "Supplementary Materials" / "s1.pdf", "Supplementary table S1.")
    (paper / "README.md").write_text("# readme\n", encoding="utf-8")
    monkeypatch.chdir(paper)
    for run in (1, 2):
        assert review.main([".", "--llm", "none", "--no-run-code"]) == 0, run
        assert sorted(p.name for p in (paper / "out").iterdir() if p.is_dir()) == ["onepaper"], run
        assert json.loads((paper / "out" / "run_details.json").read_text(encoding="utf-8"))["papers"] == 1
    old = paper / "old_out"  # an earlier output under another name is skipped by what it holds
    shutil.copytree(paper / "out", old)
    assert names(review.paper_folders(paper)[1]) == ["onepaper"]
    assert names(review.paper_folders(paper, out=paper / "results")[1]) == ["onepaper"]
    (paper / "results").mkdir()  # the --out folder of this run, even before it holds anything of ours
    make_pdf(paper / "results" / "stray.pdf")
    assert names(review.paper_folders(paper, out=paper / "results")[1]) == ["onepaper"]


def test_flat_collection_skips_folders_without_any_paper(tmp_path):
    """extra/README.txt is no article and empty/ holds nothing: neither gets a dossier; a README never becomes the
    paper; a folder with a .tex article it cannot read still gets its empty dossier."""
    col = tmp_path / "flat"
    make_paper(col / "01_a")
    (col / "02_b").mkdir()
    (col / "02_b" / "paper.md").write_text("# B\n\nThe response rate was 0.52 in 200 patients.\n", encoding="utf-8")
    (col / "empty").mkdir()
    (col / "extra").mkdir()
    (col / "extra" / "README.txt").write_text("Collection notes. The rate was 0.99 in 5 patients.\n", encoding="utf-8")
    (col / "notes").mkdir()
    (col / "notes" / "notes.md").write_text("to do\n", encoding="utf-8")
    (col / "LICENSE_files").mkdir()
    (col / "LICENSE_files" / "LICENSE.txt").write_text("CC-BY\n", encoding="utf-8")
    (col / "figures").mkdir()
    (col / "figures" / "fig1.png").write_bytes(b"\x89PNG")
    (col / "03_tex").mkdir()
    (col / "03_tex" / "main.tex").write_text("\\documentclass{article}\n", encoding="utf-8")
    root, folders = review.paper_folders(col)
    assert names(folders) == ["01_a", "02_b", "03_tex"]
    assert review.paper_file(col / "extra") is None and review.paper_file(col / "02_b").name == "paper.md"
    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert sorted(p.name for p in out.iterdir() if p.is_dir()) == ["01_a", "02_b", "03_tex"]
    det = json.loads((out / "run_details.json").read_text(encoding="utf-8"))
    assert det["papers_without_readable_file"] == ["03_tex"]


# ------------------------------------------------------------------ wrapper folder beside folders without a paper

KAGGLE = ROOT / "kaggle_data" / "AI_Robotix_Hackathon_Papers"


def test_wrapper_beside_a_folder_without_paper_is_descended(tmp_path):
    """root/AI_Robotix_Hackathon_Papers/{01_a,02_b}/paper.pdf + root/notes/readme.txt: the two papers, no notes."""
    col = tmp_path / "root"
    wrap = col / "AI_Robotix_Hackathon_Papers"
    for name in ("01_a", "02_b"):
        make_paper(wrap / name)
    (col / "notes").mkdir(parents=True)
    (col / "notes" / "readme.txt").write_text("my notes\n", encoding="utf-8")
    root, folders = review.paper_folders(col)
    assert root == wrap and names(folders) == ["01_a", "02_b"]

    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert sorted(p.name for p in out.iterdir() if p.is_dir()) == ["01_a", "02_b"]
    det = json.loads((out / "run_details.json").read_text(encoding="utf-8"))
    assert det["papers"] == 2 and det["papers_without_readable_file"] == []
    assert [p["paper"] for p in det["per_paper"]] == ["01_a", "02_b"]
    for p in det["per_paper"]:  # the statuses the dossier shows, adding up to its claims
        assert "verdicts" not in p and sum(p["claim_status"].values()) == p["claims"]
        assert set(p["claim_status"]) == {"VERIFIED", "CONTRADICTED", "CANNOT BE ASSESSED"}


def test_single_paper_wrapper_beside_empty_folder_is_descended(tmp_path):
    col = tmp_path / "root"
    make_paper(col / "wrap" / "01_only")
    (col / "extra").mkdir(parents=True)
    root, folders = review.paper_folders(col)
    assert root == col / "wrap" and names(folders) == ["01_only"]


def test_wrapper_beside_a_paper_folder_stays_flat(tmp_path):
    """A paper at the root level beside a wrapper: ambiguous, so nothing is descended (every folder is reviewed)."""
    col = tmp_path / "root"
    make_paper(col / "01_a")
    for name in ("x", "y"):
        make_paper(col / "wrap" / name)
    root, folders = review.paper_folders(col)
    assert root == col and names(folders) == ["01_a", "wrap"]


def test_two_wrappers_are_merged(tmp_path):
    col = tmp_path / "root"
    for w, ps in (("w1", ("01_a", "02_b")), ("w2", ("01_a", "03_c"))):
        for p in ps:
            make_paper(col / w / p)
        (col / w / "sources.csv").write_text("file,material_type,source_url,description\n"
                                             f"{ps[0]}/paper.pdf,paper,https://example.org/{w},main paper\n",
                                             encoding="utf-8")
    (col / "notes").mkdir()
    (col / "notes" / "todo.txt").write_text("x\n", encoding="utf-8")
    root, folders = review.paper_folders(col)
    assert names(folders) == ["01_a", "02_b", "03_c", "w2__01_a"]
    assert all(f.parent == root for f in folders) and all((f / "paper.pdf").exists() for f in folders)
    src = review.read_sources(root)
    assert src["01_a/paper.pdf"]["source_url"].endswith("/w1")
    assert src["w2__01_a/paper.pdf"]["source_url"].endswith("/w2")


def test_flat_markdown_collection_is_not_a_wrapper(tmp_path):
    """Markdown papers not named paper/main/article, one with raw/ and processed/ text folders: both papers."""
    col = tmp_path / "mdcol"
    files = {"smith2020/smith2020.md": "# Smith\n\ntext", "smith2020/raw/README.txt": "raw files",
             "smith2020/processed/notes.txt": "n", "jones2021/jones2021.md": "# Jones\n\ntext",
             "jones2021/data/x.csv": "a\n1\n"}
    for rel, text in files.items():
        (col / rel).parent.mkdir(parents=True, exist_ok=True)
        (col / rel).write_text(text, encoding="utf-8")
    root, folders = review.paper_folders(col)
    assert root == col.resolve() and names(folders) == ["jones2021", "smith2020"]


def test_one_paper_per_wrapper_is_merged(tmp_path):
    """batches/{2019/pA/paper.pdf, 2020/pB/paper.pdf}: two wrappers with one paper each are merged."""
    col = tmp_path / "batches"
    make_paper(col / "2019" / "pA")
    make_paper(col / "2020" / "pB")
    root, folders = review.paper_folders(col)
    assert names(folders) == ["pA", "pB"] and all((f / "paper.pdf").exists() for f in folders)


def test_dot_paths_give_a_real_paper_id(tmp_path, monkeypatch):
    paper = make_paper(tmp_path / "01_only")
    monkeypatch.chdir(paper)
    root, folders = review.paper_folders(Path("."))
    assert root == paper.resolve().parent and names(folders) == ["01_only"]
    monkeypatch.chdir(paper / "data")
    root, folders = review.paper_folders(Path(".."))
    assert root == paper.resolve().parent and names(folders) == ["01_only"]
    out = tmp_path / "out"
    monkeypatch.chdir(paper)
    assert review.main([".", "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert (out / "01_only" / "dossier.json").exists()
    assert sorted(p.name for p in out.iterdir() if p.is_dir()) == ["01_only"]


@pytest.mark.skipif(not KAGGLE.exists(), reason="kaggle_data not present")
def test_kaggle_dataset_with_extra_folder(tmp_path):
    """/kaggle/input/<ds>/ with the collection and one more folder: the 5 papers, as before."""
    real = [p.name for p in review.paper_folders(KAGGLE.parent)[1]]
    assert len(real) == 5
    ds = tmp_path / "kaggle" / "input" / "ds"
    shutil.copytree(KAGGLE, ds / KAGGLE.name)
    (ds / "extra").mkdir()
    (ds / "extra" / "license.txt").write_text("CC-BY\n", encoding="utf-8")
    root, folders = review.paper_folders(tmp_path / "kaggle" / "input")
    assert root == ds / KAGGLE.name and names(folders) == real


# ------------------------------------------------------------------ dossier.refresh_status after the citation check

def _one_paper(tmp_path):
    col = tmp_path / "col"
    make_paper(col / "01_a")
    return col


def test_refresh_status_runs_after_citecheck_and_before_writing(tmp_path, monkeypatch):
    seen = []
    real = getattr(review.dossier_mod, "refresh_status", None)

    def refresh(d):  # review_paper may call it too, before the citation check; review_one calls it last
        if real:
            real(d)
        seen.append("citation_check" in d)
        if "citation_check" in d:
            d["summary"] = "REFRESHED-STATUS " + d["summary"]

    monkeypatch.setattr(review.dossier_mod, "refresh_status", refresh, raising=False)
    out = tmp_path / "out"
    assert review.main([str(_one_paper(tmp_path)), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert seen and seen[-1] is True and seen.count(True) == 1
    for ext in ("md", "html", "json"):
        assert "REFRESHED-STATUS" in (out / "01_a" / f"dossier.{ext}").read_text(encoding="utf-8"), ext


def test_refresh_status_failing_or_missing_does_not_break(tmp_path, monkeypatch):
    def boom(d):
        raise KeyError("status")

    monkeypatch.setattr(review.dossier_mod, "refresh_status", boom, raising=False)
    out = tmp_path / "out1"
    assert review.main([str(_one_paper(tmp_path)), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    d = json.loads((out / "01_a" / "dossier.json").read_text(encoding="utf-8"))
    assert d["paper_id"] == "01_a" and "citation_check" in d and (out / "01_a" / "dossier.md").exists()
    monkeypatch.delattr(review.dossier_mod, "refresh_status", raising=False)
    out = tmp_path / "out2"
    assert review.main([str(_one_paper(tmp_path)), "--out", str(out), "--llm", "none", "--no-run-code"]) == 0
    assert (out / "01_a" / "dossier.md").exists()


def test_article_text_read_before_notes(tmp_path):
    from paperaudit.dossier import find_paper

    (tmp_path / "notes.md").write_text("# Notes\nTodo.\n", encoding="utf-8")
    (tmp_path / "smith.md").write_text("# Smith\n\nWe found X.\n", encoding="utf-8")
    assert find_paper(tmp_path).name == "smith.md"
