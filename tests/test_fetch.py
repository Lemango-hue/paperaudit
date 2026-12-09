"""Fetching what a paper cites: what is detected, what is left alone, and the offline file handling."""
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from paperaudit import fetch  # noqa: E402
from paperaudit.model import Document, Kind, Sentence  # noqa: E402


def _doc(*texts, ref=None):
    ss = [Sentence(f"p1.s{i}", t, 1, "data availability") for i, t in enumerate(texts, 1)]
    if ref:
        ss.append(Sentence("p9.s1", ref, 9, "references", Kind.REFERENCE))
    return Document("t", "paper.pdf", ss)


def test_detects_repositories_and_skips_reference_list():
    d = _doc("Data are available at https://doi.org/10.5281/zen- odo.1234567 and code at github.com/ lab/tool.",
             "Raw reads are in GEO under accession GSE12345; see also 10.5061/dryad.abc123 and osf.io/xyz12.",
             "S1 Data. https://doi.org/10.1371/journal.pone.0178489.s001",
             ref="Smith J. A tool. https://github.com/other/unrelated (2019); 10.5281/zenodo.999999")
    got = {(c.kind, c.key) for c in fetch.cited_resources(d, pid="P")}
    assert ("zenodo", "1234567") in got
    assert ("github", "lab/tool") in got
    assert ("geo", "GSE12345") in got
    assert ("dryad", "abc123") in got
    assert ("osf", "xyz12") in got
    assert ("si", "10.1371/journal.pone.0178489.s001") in got
    assert ("github", "other/unrelated") not in got and ("zenodo", "999999") not in got


def test_cite_points_to_the_sentence():
    c = fetch.cited_resources(_doc("Code: https://github.com/a/b."), pid="P")[0]
    assert c.cite == "[P · paper.pdf · p. 1 · data availability · sentence p1.s1]"
    assert c.key == "a/b"


def test_plan_only_what_the_folder_lacks(tmp_path):
    d = _doc("Data: 10.5281/zenodo.1234567. Code: github.com/a/b")
    (tmp_path / "paper.pdf").write_bytes(b"%PDF")
    kinds = {c.kind for c in fetch.plan(tmp_path, d, "paper.md")}
    assert kinds == {"zenodo", "github"}
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "t.csv").write_text("a,b\n1,2\n")
    (tmp_path / "x.py").write_text("print(1)")
    assert fetch.plan(tmp_path, d, "paper.md") == []


def test_unzip_keeps_only_small_readable_files(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("repo-main/analysis.py", "print(1)")
        z.writestr("repo-main/data/table.csv", "a,b\n1,2\n")
        z.writestr("repo-main/figure.png", b"\x89PNG")
        z.writestr("repo-main/.git/config", "x")
        z.writestr("../evil.py", "x")
    rec = fetch.Fetched(fetch.Cited("github", "a/b", "[c]"))
    fetch._unzip(buf.getvalue(), tmp_path / "fetched" / "github_a_b", fetch._Budget(), rec, tmp_path)
    assert sorted(rec.files) == ["fetched/github_a_b/repo-main/analysis.py", "fetched/github_a_b/repo-main/data/table.csv"]
    assert not (tmp_path / "evil.py").exists()


def test_disabled_by_env(monkeypatch):
    monkeypatch.setenv("PAPERAUDIT_FETCH", "0")
    assert not fetch.enabled()


def test_stage_without_citations_keeps_folder(tmp_path):
    f = tmp_path / "P"
    f.mkdir()
    (f / "paper.md").write_text("# Title\n\nWe measured 12 mice and found 3 differences.\n")
    got, summ = fetch.stage(f, tmp_path / "scratch", log=lambda *a: None)
    assert got == f and summ == []


def test_stage_records_failures_offline(tmp_path, monkeypatch):
    f = tmp_path / "P"
    f.mkdir()
    (f / "paper.md").write_text("# Title\n\nData are available at https://doi.org/10.5281/zenodo.1234567.\n")

    def boom(*a, **k):
        raise OSError("offline")

    monkeypatch.setattr(fetch, "_get", boom)
    (tmp_path / "scratch").mkdir()
    got, summ = fetch.stage(f, tmp_path / "scratch", log=lambda *a: None)
    assert got != f and (got / "fetched" / "SOURCES.md").exists()
    assert summ and summ[0]["kind"] == "zenodo" and summ[0]["error"]
    assert json.loads((got / "fetched" / "summary.json").read_text())[0]["key"] == "1234567"


def test_a_tool_the_methods_used_is_not_the_papers_code():
    d = _doc("t-SNE was run using the Multicore-TSNE package (https://github.com/DmitryUlyanov/Multicore-TSNE).",
             "All analysis code is available at https://github.com/lab/paper-code.")
    got = {c.key for c in fetch.cited_resources(d, pid="P") if c.kind == "github"}
    assert got == {"lab/paper-code"}


def test_more_sources_and_listed_ones():
    d = _doc("Processed data are in ArrayExpress (E-MTAB-6149) and at huggingface.co/datasets/org/set.",
             "Our code is available at https://gitlab.com/lab/pipeline and the table at https://lab.org/files/t1.csv.",
             "Reads are in the SRA under PRJNA123456; genotypes are in dbGaP (phs000123.v1.p1); trial NCT01234567.",
             "The data that support the findings are available from the corresponding author upon reasonable request.",
             "Plasmids are available on request.")
    got = {(c.kind, c.key) for c in fetch.cited_resources(d, pid="P")}
    for k in [("arrayexpress", "E-MTAB-6149"), ("huggingface", "org/set"), ("gitlab", "lab/pipeline"),
              ("url", "https://lab.org/files/t1.csv"), ("sra", "PRJNA123456"), ("dbgap", "phs000123.v1.p1"),
              ("registry", "NCT01234567"), ("request", "data")]:
        assert k in got, k
    assert sum(1 for k, _ in got if k == "request") == 1


def test_listed_sources_need_no_network(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(fetch, "_get", boom)
    c = fetch.Cited("dbgap", "phs000123", "[P · paper.pdf · p. 1 · s · sentence 1]")
    rec = fetch.fetch_into(tmp_path, [c])[0]
    assert "controlled access" in rec.error and not rec.files and c.url


def test_on_request_names_what_and_synapse_is_listed():
    d = _doc("Code used throughout this study is available upon reasonable request from the corresponding authors.",
             "The data are available at Synapse (https://www.synapse.org/#!Synapse:syn18485175).")
    got = {(c.kind, c.key) for c in fetch.cited_resources(d, pid="P")}
    assert ("request", "code") in got and ("synapse", "syn18485175") in got
