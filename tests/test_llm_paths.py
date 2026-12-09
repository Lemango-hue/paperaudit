"""The Claude path end to end, with a fake Anthropic client (no key, no network).

The judges will most likely run `python review.py <collection> --llm auto` with ANTHROPIC_API_KEY set. These tests
walk that path with `anthropic.Anthropic` replaced by a fake whose `messages.create` answers each prompt of the
pipeline with valid JSON, and check that every argument we send exists in the installed SDK.

Run:  python -m pytest -q tests/test_llm_paths.py
"""

from __future__ import annotations

import inspect
import json
import re
import shutil
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

anthropic = pytest.importorskip("anthropic")

import review  # noqa: E402
from paperaudit import llm as llm_mod  # noqa: E402

MEIGS = ROOT / "kaggle_data" / "AI_Robotix_Hackathon_Papers" / "01_Meigs_2008_Type_2_Diabetes"
_LINE = re.compile(r"^\[([^\]]+)\] \(([^)]*)\) (.+)$")


def _answer(system: str, user: str) -> str:
    """A plausible, valid answer for each prompt of the pipeline, chosen by words of its system prompt."""
    if "single word OK" in system:
        return "OK"
    if "extract the claims" in system:  # claims.CLAIM_SYSTEM
        rows = [m for m in map(_LINE.match, user.splitlines()) if m]
        pick = [m for m in rows if re.search(r"\d", m.group(3))][:4] or rows[:4]
        return json.dumps({"claims": [{"text": m.group(3), "type": "result", "source_ids": [m.group(1)]}
                                      for m in pick]})
    if "backs a claim" in system:  # verify.JUDGE_SYSTEM
        passages = user.split("PASSAGES:", 1)[-1].splitlines()
        rows = [m for m in map(_LINE.match, passages) if m and "claim's own sentence" not in m.group(2)]
        if not rows:
            return json.dumps({"verdict": "unsupported", "confidence": 0.5, "evidence": [],
                               "rationale": "No passage was given.", "issues": []})
        text = rows[0].group(3)
        quote = text[:80].rsplit(" ", 1)[0] if len(text) > 80 else text
        return json.dumps({"verdict": "supported", "confidence": 0.8,
                           "evidence": [{"id": rows[0].group(1), "quote": quote, "role": "supports"}],
                           "rationale": "The passage states it.", "issues": []})
    if "summarise what a scientific paper claims" in system:  # dossier.SUMMARY_SYSTEM
        return json.dumps({"summary": "The paper reports a study of a cohort and states its main findings about "
                                      "the association between the measured factors and the outcome, with effect "
                                      "sizes and confidence intervals given for each comparison."})
    if "Questions for the authors" in system:  # dossier.QUESTIONS_SYSTEM
        return json.dumps({"questions": ["Claim 1: could you give the exact number of participants analysed?",
                                         "Claim 2: which test produced the reported P value, and was it adjusted?"]})
    if "reproduce numbers" in system:  # analysis.SYSTEM
        return json.dumps({"computable": False, "reason": "fake client: not computed"})
    if "compare findings" in system:  # collection.CONFLICT_SYSTEM
        return json.dumps({"relation": "unrelated", "why": "fake client"})
    return "{}"


class FakeMessages:
    def __init__(self, owner: "FakeAnthropic"):
        self.owner = owner

    def create(self, **kw):
        with self.owner.lock:
            self.owner.calls.append(kw)
            n = len(self.owner.calls)
        if self.owner.fail_after is not None and n > self.owner.fail_after:
            raise anthropic.APIConnectionError(request=anthropic._exceptions.httpx2.Request(
                "POST", "https://api.anthropic.com/v1/messages"))
        if self.owner.stop_reason == "refusal":
            return SimpleNamespace(content=[], usage=SimpleNamespace(input_tokens=120, output_tokens=2),
                                   stop_reason="refusal")
        text = _answer(kw.get("system", ""), kw["messages"][0]["content"])
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)],
                               usage=SimpleNamespace(input_tokens=120, output_tokens=40),
                               stop_reason="end_turn")


class FakeAnthropic:
    """Stands in for anthropic.Anthropic; `fail_after` = number of calls answered before every call raises;
    `stop_reason` = "refusal" makes every call a refusal; `profile` = the credentials the SDK found on disk."""
    instances: list["FakeAnthropic"] = []
    fail_after: int | None = None
    stop_reason = "end_turn"
    profile = None

    def __init__(self, **kw):
        self.kw, self.calls, self.lock, self.options = kw, [], threading.Lock(), []
        self.credentials = FakeAnthropic.profile
        self.messages = FakeMessages(self)
        FakeAnthropic.instances.append(self)

    def with_options(self, **kw):
        self.options.append(kw)
        return self


@pytest.fixture
def fake_claude(monkeypatch):
    for v in ("PAPERAUDIT_MODEL", "PAPERAUDIT_EFFORT", "ANTHROPIC_AUTH_TOKEN"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-not-a-real-key")
    FakeAnthropic.instances, FakeAnthropic.fail_after = [], None
    FakeAnthropic.stop_reason, FakeAnthropic.profile = "end_turn", None
    monkeypatch.setattr(anthropic, "Anthropic", FakeAnthropic)
    return FakeAnthropic


def _toy_collection(root: Path, names=("01_trial",)) -> Path:
    """The same toy paper selftest builds (review.selftest): text paper + CSV."""
    col = root / "collection"
    for name in names:
        p = col / name / "data"
        p.mkdir(parents=True)
        (col / name / "paper.md").write_text(
            "# A trial of drug X\n\n## Abstract\n\nIn 400 patients of the Framingham Heart Study, drug X lowered "
            "systolic pressure. The response rate was 0.62 in the treated group and 0.41 in the placebo group "
            "(P = 0.003).\n\n## Results\n\nThe response rate was 0.52 in the treated group and 0.41 in the placebo "
            "group.\n", encoding="utf-8")
        (p / "response.csv").write_text("group,patients,response_rate\ntreated group,200,0.52\n"
                                        "placebo group,200,0.41\n", encoding="utf-8")
    return col


def _check_outputs(out: Path, papers: list[str]) -> dict:
    for name in papers:
        for f in ("dossier.md", "dossier.json", "dossier.html"):
            assert (out / name / f).exists(), f"{name}/{f} missing"
        json.loads((out / name / "dossier.json").read_text(encoding="utf-8"))
    assert (out / "collection_summary.md").exists()
    return json.loads((out / "run_details.json").read_text(encoding="utf-8"))


def test_sdk_accepts_every_argument_we_send(fake_claude):
    """Each keyword passed to messages.create exists in the installed SDK; effort is a valid OutputConfigParam."""
    from anthropic.resources.messages import Messages
    from anthropic.types import OutputConfigParam

    llm = llm_mod.AnthropicLLM()
    assert llm.model == "claude-haiku-5-5" and llm.price[0] > 0
    assert llm.complete("Answer with the single word OK.", "ping", max_tokens=16) == "OK"
    kw = fake_claude.instances[0].calls[0]
    params = inspect.signature(Messages.create).parameters
    assert set(kw) <= set(params), set(kw) - set(params)
    assert set(kw["output_config"]) <= set(OutputConfigParam.__annotations__)
    assert kw["output_config"]["effort"] in ("low", "medium", "high", "xhigh", "max")
    assert isinstance(kw["system"], str) and kw["messages"][0]["role"] == "user"
    assert llm.usage == {"calls": 1, "input_tokens": 120, "output_tokens": 40} and llm.cost() > 0


def _run_judge_path(fake_claude, col: Path, out: Path) -> dict:
    assert review.main([str(col), "--out", str(out), "--llm", "auto", "--workers", "2"]) == 0
    papers = sorted(p.name for p in col.iterdir() if p.is_dir())
    det = _check_outputs(out, papers)
    assert det["backend"] == "anthropic:claude-haiku-5-5"
    assert det["llm_usage"]["input_tokens"] > 0 and det["llm_usage"]["output_tokens"] > 0
    assert det["estimated_cost_usd"] > 0
    assert not det["model_switched_off"]
    judged = [json.loads((out / p / "dossier.json").read_text(encoding="utf-8"))["judged_by"] for p in papers]
    assert any(j.startswith("anthropic:") for j in judged), judged
    calls = [c for i in fake_claude.instances for c in i.calls]
    assert any("backs a claim" in c["system"] for c in calls)  # the claims were judged by the model
    return det


def test_judge_path_toy_collection(fake_claude, tmp_path):
    _run_judge_path(fake_claude, _toy_collection(tmp_path), tmp_path / "out")


@pytest.mark.skipif(not MEIGS.exists(), reason="kaggle_data not present")
def test_judge_path_real_paper(fake_claude, tmp_path):
    """One paper of the hackathon collection (PDF + data), as the judges would run it."""
    col = tmp_path / "col"
    shutil.copytree(MEIGS, col / MEIGS.name)
    _run_judge_path(fake_claude, col, tmp_path / "out")


def test_claude_always_failing_keeps_rule_dossiers(fake_claude, tmp_path):
    """messages.create raises on every call: the preflight switches the model off, rule dossiers are written."""
    fake_claude.fail_after = 0
    col = _toy_collection(tmp_path, ("01_trial", "02_followup"))
    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "auto"]) == 0
    det = _check_outputs(out, ["01_trial", "02_followup"])
    assert det["backend"] == "rules" and "did not answer" in det["backend_note"]
    for p in ("01_trial", "02_followup"):
        assert json.loads((out / p / "dossier.json").read_text(encoding="utf-8"))["judged_by"] == "rules"


def test_claude_failing_mid_run_is_switched_off(fake_claude, tmp_path):
    """The preflight answers, then every call fails: the breaker trips and no paper is left without a dossier."""
    fake_claude.fail_after = 1
    col = _toy_collection(tmp_path, ("01_trial", "02_followup"))
    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "auto", "--workers", "1"]) == 0
    det = _check_outputs(out, ["01_trial", "02_followup"])
    assert det["model_switched_off"] and "APIConnectionError" in det["model_switched_off"]
    assert det["backend"] == "anthropic:claude-haiku-5-5"


# ------------------------------------------------------------------ breaker and context-size errors

class _Boom(llm_mod.LLM):
    def __init__(self, exc):
        self.exc, self.name = exc, "boom"

    def complete(self, system, user, max_tokens=2048):
        raise self.exc


def test_too_long_request_does_not_trip_the_breaker():
    import requests

    resp = requests.Response()
    resp.status_code, resp._content = 400, b'{"error":"the input length exceeds the available context size"}'
    for exc in (requests.HTTPError("400 Bad Request: " + resp.text, response=resp),
                RuntimeError("Error code: 400 - prompt is too long: 250000 tokens > 200000 maximum"),
                llm_mod.PromptTooLong("x")):
        g = llm_mod.Guarded(_Boom(exc), trip=2)
        for _ in range(5):
            with pytest.raises(Exception):
                g.complete("s", "u")
        assert g.fails == 0 and not g.disabled_reason
    g = llm_mod.Guarded(_Boom(ConnectionError("connection refused")), trip=2)
    for _ in range(2):
        with pytest.raises(ConnectionError):
            g.complete("s", "u")
    assert g.disabled_reason
    assert not llm_mod.is_too_long(ValueError("model did not return JSON: the context window was"))


def test_ollama_keeps_the_server_message(monkeypatch):
    import requests

    class R:
        status_code, reason, text = 400, "Bad Request", '{"error":"input exceeds the available context size"}'

    calls = []
    monkeypatch.setattr(requests, "post", lambda *a, **k: calls.append(1) or R())
    o = llm_mod.OllamaLLM(model="m", host="http://localhost:1")
    with pytest.raises(requests.HTTPError) as e:
        o.complete("s", "u")
    assert "exceeds the available context" in str(e.value) and len(calls) == 1  # no pointless retries
    assert llm_mod.is_too_long(e.value)


# ------------------------------------------------------------------ analysis: catalogue cap, controls

def _bundle():
    from paperaudit.data import DataBundle, Table

    tabs = [Table(file=f"data/t{i}.csv", sheet="", header=[f"col_{i}_{j}" for j in range(30)],
                  rows=[[f"value {i} {j} {k}" for j in range(30)] for k in range(20)], row_numbers=list(range(2, 22)))
            for i in range(40)]
    tabs.append(Table(file="data/cohort.csv", sheet="", header=["Tumor type", "CEA"],
                      rows=[["Normal", 1.0], ["Normal", 2.0], ["Breast", 5.0], ["Lung", 7.0]], row_numbers=[2, 3, 4, 5]))
    return DataBundle(folder="x", tables=tabs)


def test_catalogue_is_capped_and_ranked():
    from paperaudit.analysis import CATALOGUE_MAX_CHARS, catalogue

    b = _bundle()
    c = catalogue(b, "Median CEA by tumor type in 2 cancers")
    assert len(c) <= CATALOGUE_MAX_CHARS
    assert c.splitlines()[0].startswith('TABLES["data/cohort.csv"]')  # the related table comes first
    assert "category counts" in c.splitlines()[0] and "Normal 2" in c.splitlines()[0]
    assert re.search(r"^\d+ more tables omitted$", c.splitlines()[-1])


def test_recompute_flags_controls_mixed_with_patients():
    from paperaudit.analysis import recompute

    b = _bundle()
    b.tables = b.tables[-1:]

    class M(llm_mod.LLM):
        name = "m"

        def __init__(self, code):
            self.code = code

        def complete_json(self, system, user, max_tokens=2048, retries=2):
            assert "control level" in system
            return {"computable": True, "reported": "3.5", "n_used": 4, "table": "data/cohort.csv",
                    "quantity": "median CEA", "code": self.code}

    claim = "The median CEA was 3.5 in the cancers studied."
    mixed = 'import statistics\nRESULT = statistics.median([r[1] for r in TABLES["data/cohort.csv"]["rows"]])'
    r = recompute(claim, b, M(mixed))
    assert r["status"] == "failed" and r["detail"] == "plan mismatch: did not exclude controls"
    clean = ('import statistics\nRESULT = statistics.median([r[1] for r in TABLES["data/cohort.csv"]["rows"] '
             'if r[0] != "Normal"]) - 2.5')
    r = recompute(claim, b, M(clean))
    assert r["status"] == "reproduced", r


# ------------------------------------------------------------------ refusals are failures of one request

def test_refusals_do_not_switch_the_model_off(fake_claude):
    fake_claude.stop_reason = "refusal"
    g = llm_mod.Guarded(llm_mod.AnthropicLLM(), trip=3)
    for _ in range(5):
        with pytest.raises(llm_mod.ModelRefused):
            g.complete("s", "u")
    assert g.fails == 0 and not g.disabled_reason
    fake_claude.stop_reason = "end_turn"
    assert g.complete("Answer with the single word OK.", "ping") == "OK"


def test_run_with_every_call_refused_keeps_the_model(fake_claude, tmp_path):
    """Every request refused, the preflight included: the backend answered, so it stays on; rule dossiers stand."""
    fake_claude.stop_reason = "refusal"
    col = _toy_collection(tmp_path, ("01_trial", "02_followup"))
    out = tmp_path / "out"
    assert review.main([str(col), "--out", str(out), "--llm", "auto", "--workers", "1"]) == 0
    det = _check_outputs(out, ["01_trial", "02_followup"])
    assert det["backend"] == "anthropic:claude-haiku-5-5" and not det["model_switched_off"]
    assert len([c for i in fake_claude.instances for c in i.calls]) > 5


# ------------------------------------------------------------------ --llm auto without a key in the environment

_CRED_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_BASE_URL", "OPENAI_API_KEY", "ANTHROPIC_PROFILE",
              "ANTHROPIC_IDENTITY_TOKEN", "ANTHROPIC_IDENTITY_TOKEN_FILE", "ANTHROPIC_FEDERATION_RULE_ID",
              "ANTHROPIC_ORGANIZATION_ID", "PAPERAUDIT_MODEL", "PAPERAUDIT_EFFORT", "PAPERAUDIT_OLLAMA_MODEL")


@pytest.fixture
def no_env(monkeypatch, tmp_path):
    for v in _CRED_VARS:
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("ANTHROPIC_CONFIG_DIR", str(tmp_path / "anthropic_config"))  # no profile on disk
    monkeypatch.setattr(llm_mod, "ollama_models", lambda *a, **k: None)  # no Ollama running
    return monkeypatch


def test_auto_picks_a_running_ollama(no_env):
    no_env.setattr(llm_mod, "ollama_models", lambda *a, **k: ["nomic-embed-text:latest", "qwen2.5:7b"])
    no_env.setattr(llm_mod.OllamaLLM, "complete", lambda self, s, u, max_tokens=2048: "OK")
    no_env.setenv("PAPERAUDIT_OLLAMA_MODEL", "qwen2.5:7b")
    llm = llm_mod.make_llm("auto")
    assert llm is not None and llm.name == "ollama:qwen2.5:7b" and llm_mod.BACKEND_NOTE == llm.name


def test_auto_ollama_only_with_the_runs_model_and_a_short_preflight(no_env):
    """auto without keys: a running Ollama is used only if --model / PAPERAUDIT_OLLAMA_MODEL / the default model is
    installed (never "the first model on the list"), and its preflight is one request of at most 60 s."""
    no_env.setattr(llm_mod, "ollama_models", lambda *a, **k: ["llama3:8b", "qwen2.5:7b"])
    sent = []

    def post(url, json=None, timeout=None, **k):
        sent.append(timeout)
        raise ConnectionError("read timed out")

    import requests
    no_env.setattr(requests, "post", post)
    no_env.setattr(llm_mod.time, "sleep", lambda s: None)
    assert llm_mod.make_llm("auto") is None and sent == []  # default model not installed: nothing sent
    assert llm_mod.make_llm("auto", "mistral") is None and sent == []  # --model not installed either
    no_env.setenv("PAPERAUDIT_OLLAMA_MODEL", "llama3:8b")
    assert llm_mod.make_llm("auto") is None  # installed, but it does not answer: rules, after ONE short request
    assert sent == [llm_mod.AUTO_OLLAMA_TIMEOUT] and sent[0] <= 60
    no_env.setattr(llm_mod.OllamaLLM, "complete", lambda self, s, u, max_tokens=2048: "OK")
    llm = llm_mod.make_llm("auto", "qwen2.5:7b")
    assert llm is not None and llm.name == "ollama:qwen2.5:7b"
    assert (llm.inner.timeout, llm.inner.retries) == (900.0, 2)  # the real run keeps its own timeout and retries


def test_auto_uses_the_sdk_profile(no_env, fake_claude):
    for v in _CRED_VARS:  # fake_claude set a key: remove it, the credentials come from the profile
        no_env.delenv(v, raising=False)
    fake_claude.profile = object()
    llm = llm_mod.make_llm("auto")
    assert llm is not None and llm.name == "anthropic:claude-haiku-5-5"
    client = fake_claude.instances[-1]
    assert client.options == [{"max_retries": 0, "timeout": 20.0}] and len(client.calls) == 1  # one quick probe
    assert llm.inner.client is client


def test_auto_ollama_failing_hands_over_to_the_profile(no_env, fake_claude):
    for v in _CRED_VARS:
        no_env.delenv(v, raising=False)
    fake_claude.profile = object()
    no_env.setattr(llm_mod, "ollama_models", lambda *a, **k: ["qwen2.5:7b"])
    no_env.setenv("PAPERAUDIT_OLLAMA_MODEL", "qwen2.5:7b")

    def down(self, s, u, max_tokens=2048):
        raise ConnectionError("ollama stopped")

    no_env.setattr(llm_mod.OllamaLLM, "complete", down)
    llm = llm_mod.make_llm("auto")
    assert llm is not None and llm.name.startswith("anthropic:")


def test_auto_profile_failing_gives_rules(no_env, fake_claude):
    for v in _CRED_VARS:
        no_env.delenv(v, raising=False)
    fake_claude.profile, fake_claude.fail_after = object(), 0
    assert llm_mod.make_llm("auto") is None
    assert "did not answer" in llm_mod.BACKEND_NOTE and "rules used" in llm_mod.BACKEND_NOTE


def test_auto_without_credentials_is_quick_and_sends_nothing(no_env):
    """The real SDK with no key, no profile and no Ollama: rules, at once, without a single request."""
    import time

    def never(self, *a, **k):
        raise AssertionError("no request may be sent without credentials")

    no_env.setattr(llm_mod.AnthropicLLM, "complete", never)
    t = time.time()
    assert llm_mod.make_llm("auto") is None
    assert time.time() - t < 5 and "rules used" in llm_mod.BACKEND_NOTE


def test_ollama_probe_gives_up_fast():
    import time

    t = time.time()
    assert llm_mod.ollama_models("http://127.0.0.1:9", timeout=1.0) is None
    assert time.time() - t < 5
