"""Pluggable language-model backends.

  anthropic  Claude through the Messages API (needs ANTHROPIC_API_KEY, internet)
  openai     any OpenAI-compatible server: Ollama, vLLM, LM Studio, OpenAI
  hf         a local Hugging Face model with transformers (works offline on Kaggle)
  none       no model: the pipeline falls back to rules + lexical retrieval
  auto       ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN -> anthropic; OPENAI_BASE_URL / OPENAI_API_KEY -> openai;
             otherwise a running Ollama that has the run's model installed (--model, PAPERAUDIT_OLLAMA_MODEL or the
             default; preflight of at most 60 s, no retry), then the Anthropic SDK profile (`ant auth login`), then none

All backends expose the same two calls: complete() and complete_json().
"""

from __future__ import annotations

import json
import os
import threading
import re
import time
from typing import Any, Optional


# $ per million tokens (input, output), Anthropic first-party API rates
_TRACK_LOCK = threading.Lock()
# the main model does the bulk of the work; the referee checks its accusations and reads figures (see make_llm)
DEFAULT_MODEL = "claude-haiku-5-5"
REFEREE_MODEL = "claude-opus-5-5"
SECOND_MODEL = "claude-sonnet-5-5"  # second opinion on the main model's "in part" / "not shown" verdicts
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}


class LLM:
    name = "none"
    price = (0.0, 0.0)  # local models: no API cost
    vision = False      # can it read images (page renders of figures)?

    def track(self, inp: int, out: int, step: str = "", cached: int = 0) -> None:
        with _TRACK_LOCK:  # papers and claims run in threads: counts must not be lost
            self._track(inp, out, step, cached)

    def _track(self, inp: int, out: int, step: str = "", cached: int = 0) -> None:
        u = self.__dict__.setdefault("usage", {"calls": 0, "input_tokens": 0, "output_tokens": 0})
        u["calls"] += 1
        u["input_tokens"] += int(inp or 0)
        u["output_tokens"] += int(out or 0)
        if cached:
            u["cache_read_tokens"] = u.get("cache_read_tokens", 0) + int(cached)
        if step:  # what each step of the review costs (run_details.json: usage_by_step)
            b = self.__dict__.setdefault("by_step", {})
            x = b.setdefault(step, {"calls": 0, "input_tokens": 0, "output_tokens": 0})
            x["calls"] += 1
            x["input_tokens"] += int(inp or 0)
            x["output_tokens"] += int(out or 0)

    def cost(self) -> float:
        u = self.__dict__.get("usage") or {}
        return (u.get("input_tokens", 0) * self.price[0] + u.get("output_tokens", 0) * self.price[1]) / 1e6

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:  # pragma: no cover
        raise NotImplementedError

    def complete_json(self, system: str, user: str, max_tokens: int = 2048, retries: int = 2) -> Any:
        msg = user
        last = ""
        for _ in range(retries + 1):
            last = self.complete(system, msg, max_tokens=max_tokens)
            parsed = extract_json(last)
            if parsed is not None:
                return parsed
            msg = user + "\n\nYour previous answer was not valid JSON. Reply with JSON only."
        raise ValueError(f"model did not return JSON: {last[:300]}")

    def complete_images(self, system: str, user: str, images: list, max_tokens: int = 2048) -> str:
        raise NotImplementedError(f"{self.name} does not read images")

    def complete_json_images(self, system: str, user: str, images: list, max_tokens: int = 2048,
                             retries: int = 1) -> Any:
        msg, last = user, ""
        for _ in range(retries + 1):
            last = self.complete_images(system, msg, images, max_tokens=max_tokens)
            parsed = extract_json(last)
            if parsed is not None:
                return parsed
            msg = user + "\n\nYour previous answer was not valid JSON. Reply with JSON only."
        raise ValueError(f"model did not return JSON: {last[:300]}")


def _step_of(system) -> str:
    """A short name for the step a request belongs to, from its system prompt's first words."""
    t = system if isinstance(system, str) else " ".join(str(b.get("text", "")) for b in system or [] if isinstance(b, dict))
    t = t.lower()
    for key, name in (("senior reviewer", "expert"), ("extract the claims", "claims"), ("checking whether a paper", "verdicts"),
                      ("summarise what", "summary"), ("questions for the authors", "questions"),
                      ("against one of its figures", "figures"), ("compare findings from two", "conflicts"), ("reproduce numbers", "recompute")):
        if key in t:
            return name
    return "recompute" if "python" in t or "table" in t else "other"


def warn(msg: str) -> None:
    import sys
    print(f"[paperaudit] {msg}"[:300], file=sys.stderr)


class PromptTooLong(RuntimeError):
    """The request does not fit the model's context window: a property of this one request, not of the backend."""


class ModelRefused(RuntimeError):
    """The model declined this one request (stop_reason "refusal"): the backend answered, so it works."""


def is_request_failure(e: BaseException) -> bool:
    """A failure of this one request (too long, refused), not of the backend: it never switches the model off."""
    return isinstance(e, ModelRefused) or is_too_long(e)


_TOO_LONG = re.compile(r"exceeds? the (?:available )?context|context[ _](?:length|size|window)|prompt is too long|"
                       r"too many tokens|maximum context", re.I)


def is_too_long(e: BaseException) -> bool:
    """Anthropic 400 "prompt is too long", Ollama 400 "... exceeds the available context size", OpenAI-style
    "maximum context length": the request was too big. The server answered, so the backend works."""
    if isinstance(e, PromptTooLong):
        return True
    text = str(e)
    if text.startswith("model did not return JSON"):  # the model's own words follow: not a server message
        return False
    resp = getattr(e, "response", None)
    try:
        text += " " + str(getattr(resp, "text", "") or "")
    except Exception:
        pass
    text += " " + str(getattr(e, "body", "") or "")
    return bool(_TOO_LONG.search(text))


def extract_json(text: str) -> Optional[Any]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    for opener, closer in (("[", "]"), ("{", "}")):
        i, j = text.find(opener), text.rfind(closer)
        if i != -1 and j > i:
            try:
                return json.loads(text[i:j + 1])
            except json.JSONDecodeError:
                continue
    return None


class AnthropicLLM(LLM):
    """Claude through the official SDK. Credentials: ANTHROPIC_API_KEY or an `ant auth login` profile.

    Checked against anthropic 2.17 (inspect.signature(Messages.create)): model, max_tokens, system (str),
    messages and output_config={"effort": "low|medium|high|xhigh|max"} (OutputConfigParam) are all first-class
    keyword arguments; the reply is a Message whose .content holds blocks (text blocks: .type == "text", .text;
    thinking blocks are skipped), .usage.input_tokens / .output_tokens, and .stop_reason in end_turn, max_tokens,
    stop_sequence, tool_use, pause_turn, refusal, model_context_window_exceeded. A model that rejects the effort
    setting (HTTP 400 naming it) is asked again without it, once, and never again in the run."""
    name = "anthropic"
    EFFORTS = ("low", "medium", "high", "xhigh", "max")
    vision = True

    def __init__(self, model: str | None = None):
        import anthropic

        self.model = model or os.environ.get("PAPERAUDIT_MODEL", DEFAULT_MODEL)
        self.referee = None
        self.client = anthropic.Anthropic(max_retries=4)
        self.price = PRICES.get(self.model, (0.0, 0.0))
        self.name = f"anthropic:{self.model}"
        effort = os.environ.get("PAPERAUDIT_EFFORT", "low").strip().lower()
        self.effort = effort if effort in self.EFFORTS else "low"

    def complete_images(self, system: str, user: str, images: list, max_tokens: int = 2048) -> str:
        """The same request with page images (PNG bytes) before the text."""
        import base64

        content = [{"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                 "data": base64.b64encode(png).decode("ascii")}} for png in images]
        return self.complete(system, content + [{"type": "text", "text": user}], max_tokens)

    def complete(self, system: str, user, max_tokens: int = 2048) -> str:
        effort = self.effort
        if effort and _step_of(system) == "expert":  # the expert assessment thinks harder than the bulk steps
            effort = os.environ.get("PAPERAUDIT_SENIOR_EFFORT", "medium").strip().lower()
            effort = effort if effort in self.EFFORTS else self.effort
        extra = {"output_config": {"effort": effort}} if effort else {}
        try:
            r = self.client.messages.create(
                model=self.model,
                max_tokens=max(max_tokens, 4000),  # room for adaptive thinking before the answer
                system=system,
                messages=[{"role": "user", "content": user}],  # text, or image blocks then text
                **extra,
            )
        except Exception as e:
            if extra and getattr(e, "status_code", None) == 400 and re.search(r"effort|output_config", str(e), re.I):
                warn(f"{self.model} does not take an effort setting; asking without it")
                self.effort = ""
                return self.complete(system, user, max_tokens)
            raise
        u = getattr(r, "usage", None)
        self.track(getattr(u, "input_tokens", 0) or 0, getattr(u, "output_tokens", 0) or 0, step=_step_of(system),
                   cached=getattr(u, "cache_read_input_tokens", 0) or 0)
        if r.stop_reason == "refusal":
            raise ModelRefused("model declined the request (stop_reason refusal)")
        text = "".join(getattr(b, "text", "") or "" for b in (r.content or []) if getattr(b, "type", "") == "text")
        if not text.strip():
            if r.stop_reason == "model_context_window_exceeded":
                raise PromptTooLong("prompt is too long for the model's context window")
            if r.stop_reason == "max_tokens":
                raise RuntimeError(f"no answer within max_tokens={max(max_tokens, 4000)}")
        return text


class OpenAICompatLLM(LLM):
    def __init__(self, model: str | None = None, base_url: str | None = None, api_key: str | None = None):
        self.model = model or os.environ.get("PAPERAUDIT_MODEL", "qwen2.5:7b-instruct")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1")).rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "ollama")
        self.name = f"openai:{self.model}"

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:
        import requests

        body = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        r = requests.post(f"{self.base_url}/chat/completions", json=body,
                          headers={"Authorization": f"Bearer {self.api_key}"}, timeout=600)
        if r.status_code >= 400:  # keep the server's own message (e.g. "maximum context length is ...")
            raise requests.HTTPError(f"{r.status_code} {r.reason}: {r.text[:300]}", response=r)
        return r.json()["choices"][0]["message"]["content"]


class OllamaLLM(LLM):
    """Native Ollama API: thinking off and JSON-constrained decoding -> ~10x faster, never malformed JSON."""

    def __init__(self, model: str | None = None, host: str | None = None, think: bool | None = None,
                 num_ctx: int | None = None):
        self.model = model or os.environ.get("PAPERAUDIT_MODEL", "cyber-ornith-35b:latest")
        self.host = (host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        if not self.host.startswith("http"):
            self.host = "http://" + self.host
        self.think = think if think is not None else os.environ.get("PAPERAUDIT_THINK", "0") == "1"
        self.num_ctx = num_ctx or int(os.environ.get("PAPERAUDIT_NUM_CTX", "16384"))
        self.name = f"ollama:{self.model}"
        self._json = False
        self.timeout, self.retries = 900.0, 2  # per request; the --llm auto preflight shortens both

    def _chat(self, system: str, user: str, max_tokens: int, fmt: str | None) -> str:
        import requests

        body = {"model": self.model, "stream": False, "think": self.think,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "options": {"temperature": 0, "num_predict": max_tokens, "num_ctx": self.num_ctx}}
        if fmt:
            body["format"] = fmt
        last = max(0, int(self.retries))
        for attempt in range(last + 1):
            try:
                r = requests.post(f"{self.host}/api/chat", json=body, timeout=self.timeout)
                if r.status_code >= 400:  # keep Ollama's message ("... exceeds the available context size")
                    raise requests.HTTPError(f"{r.status_code} {r.reason}: {r.text[:300]}", response=r)
                j = r.json()
                self.track(j.get("prompt_eval_count", 0), j.get("eval_count", 0))
                return j["message"]["content"]
            except Exception as e:
                status = getattr(getattr(e, "response", None), "status_code", None) or 0
                if attempt == last or is_too_long(e) or (400 <= status < 500 and status != 429):
                    raise  # asking the same thing again cannot help
                time.sleep(2 * (attempt + 1))
        return ""

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:
        return self._chat(system, user, max_tokens, None)

    def complete_json(self, system: str, user: str, max_tokens: int = 2048, retries: int = 2) -> Any:
        last = ""
        for _ in range(retries + 1):
            last = self._chat(system, user, max_tokens, "json")
            parsed = extract_json(last)
            if parsed is not None:
                # constrained decoding returns an object; unwrap {"claims": [...]} style answers
                if isinstance(parsed, dict) and len(parsed) == 1 and isinstance(next(iter(parsed.values())), list):
                    return next(iter(parsed.values()))
                return parsed
        raise ValueError(f"model did not return JSON: {last[:300]}")


class HFLLM(LLM):
    """Local transformers model. On Kaggle, attach the model as a dataset / Kaggle Model and pass its path."""

    def __init__(self, model: str | None = None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        path = model or os.environ.get("PAPERAUDIT_MODEL", "Qwen/Qwen2.5-7B-Instruct")
        self.tok = AutoTokenizer.from_pretrained(path)
        kwargs: dict = {"torch_dtype": torch.bfloat16 if torch.cuda.is_available() else torch.float32,
                        "device_map": "auto"}
        if os.environ.get("PAPERAUDIT_4BIT"):
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True,
                                                               bnb_4bit_compute_dtype=torch.bfloat16)
        self.model = AutoModelForCausalLM.from_pretrained(path, **kwargs)
        self.name = f"hf:{path.rstrip('/').split('/')[-1]}"

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:
        import torch

        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        ids = self.tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to(self.model.device)
        with torch.no_grad():
            out = self.model.generate(ids, max_new_tokens=max_tokens, do_sample=False,
                                      pad_token_id=self.tok.eos_token_id)
        return self.tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)


class Guarded(LLM):
    """Wraps a backend so that a run never dies on it: after `trip` consecutive failures (no credit, revoked key,
    server down) the model is switched off for the rest of the run and every caller falls back to rules at once,
    instead of waiting on retries paper after paper. What happened is recorded for run_details.json.
    A request that is too long for the context window, or that the model refuses (ModelRefused), is not a backend
    failure: that call still fails (the caller falls back for it), but it neither counts towards switching the model
    off nor resets the count."""

    def __init__(self, inner: LLM, trip: int = 3):
        self.inner, self.trip, self.fails, self.disabled_reason = inner, trip, 0, ""
        self.name = inner.name
        self.price = getattr(inner, "price", (0.0, 0.0))

    @property
    def usage(self):
        return getattr(self.inner, "usage", {})

    @property
    def by_step(self):
        return getattr(self.inner, "by_step", {})

    @property
    def referee(self):
        return getattr(self.inner, "referee", None)

    @property
    def second(self):
        return getattr(self.inner, "second", None)

    def cost(self) -> float:  # the referee's calls count too, the second opinion's and the expert's fallback model's
        extra = [getattr(self.inner, k, None) for k in ("referee", "second", "senior_fallback")]
        return self.inner.cost() + sum(x.cost() for x in extra if x is not None)

    def _call(self, fn, *a, **k):
        if self.disabled_reason:
            raise RuntimeError(f"model switched off: {self.disabled_reason}")
        try:
            out = fn(*a, **k)
            self.fails = 0
            return out
        except Exception as e:
            if is_request_failure(e):
                raise
            self.fails += 1
            if self.fails >= self.trip:
                self.disabled_reason = f"{self.trip} consecutive failures, last: {type(e).__name__}: {str(e)[:160]}"
                warn(f"{self.name}: {self.disabled_reason}; continuing with rules")
            raise

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> str:
        return self._call(self.inner.complete, system, user, max_tokens)

    def complete_json(self, system: str, user: str, max_tokens: int = 2048, retries: int = 2) -> Any:
        return self._call(self.inner.complete_json, system, user, max_tokens, retries)

    @property
    def vision(self) -> bool:
        return bool(getattr(self.inner, "vision", False))

    def complete_json_images(self, system: str, user: str, images: list, max_tokens: int = 2048,
                             retries: int = 1) -> Any:
        return self._call(self.inner.complete_json_images, system, user, images, max_tokens, retries)


class SessionLLM(LLM):
    """Claude through the local Claude Code command line (`claude -p`), billed to the signed-in Claude plan instead of
    an API key: for testing the pipeline without spending API credit. ANTHROPIC_API_KEY is removed from the child's
    environment so the plan's sign-in is used. Tools are off; images are written to a temporary folder and the model
    may only Read that folder. The tokens it reports are tracked at API prices, as an estimate of what the API would
    cost."""
    ALIASES = {"claude-haiku-5-5": "haiku", "claude-sonnet-5-5": "sonnet", "claude-opus-5-5": "opus"}
    vision = True

    def __init__(self, model: str | None = None):
        import shutil

        self.model = model or os.environ.get("PAPERAUDIT_MODEL", DEFAULT_MODEL)
        self.exe = shutil.which("claude") or shutil.which("claude.cmd") or shutil.which("claude.exe")
        if not self.exe:
            raise RuntimeError("the claude command line is not installed")
        self.referee = None
        self.price = PRICES.get(self.model, (0.0, 0.0))
        self.name = f"session:{self.model}"

    def _run(self, system: str, user: str, tools: str = "", add_dir: str = "") -> str:
        import json as _json
        import subprocess

        env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
        cmd = [self.exe, "-p", "--model", self.ALIASES.get(self.model, self.model), "--output-format", "json",
               "--no-session-persistence", "--system-prompt", system, "--tools", tools or ""]
        if add_dir:
            cmd += ["--add-dir", add_dir, "--allowedTools", "Read"]
        last = None
        for attempt in range(3):
            r = subprocess.run(cmd, input=user, capture_output=True, text=True, encoding="utf-8", env=env,
                               timeout=900)
            try:
                out = _json.loads(r.stdout)
            except ValueError:
                last = RuntimeError(f"claude -p gave no JSON (exit {r.returncode}): {(r.stderr or r.stdout)[:200]}")
                continue
            u = out.get("usage") or {}
            self.track(u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                       u.get("output_tokens", 0), step=_step_of(system), cached=u.get("cache_read_input_tokens", 0))
            if out.get("is_error"):
                last = RuntimeError(f"claude -p error: {str(out.get('result'))[:200]}")
                continue
            return str(out.get("result") or "")
        raise last

    def complete(self, system: str, user, max_tokens: int = 2048) -> str:
        if not isinstance(user, str):
            user = "\n".join(b.get("text", "") for b in user if isinstance(b, dict))
        return self._run(system if isinstance(system, str) else str(system), user)

    def complete_images(self, system: str, user: str, images: list, max_tokens: int = 2048) -> str:
        import tempfile

        with tempfile.TemporaryDirectory(prefix="pa_img_") as d:
            paths = []
            for i, png in enumerate(images):
                f = os.path.join(d, f"page_{i + 1}.png")
                with open(f, "wb") as fh:
                    fh.write(png)
                paths.append(f)
            note = "Read these page images first (in order), then answer:\n" + "\n".join(paths) + "\n\n"
            return self._run(system, note + user, tools="Read", add_dir=d)


def make_llm(backend: str = "auto", model: str | None = None, preflight: bool = True) -> Optional[LLM]:
    """The model backend, or None for rules only. With preflight, one tiny request checks that the backend
    answers; if it does not (missing package, bad key, no server), the run goes on with rules and says why
    (see BACKEND_NOTE)."""
    global BACKEND_NOTE
    BACKEND_NOTE = ""
    backend = (backend or "auto").lower()
    if backend == "none":
        BACKEND_NOTE = "rules only (--llm none)"
        return None
    if backend == "auto" and not _env_configured():
        return _auto_without_env(model, preflight)
    try:
        llm = _build(backend, model)
    except Exception as e:
        if backend != "auto":
            warn(f"backend {backend!r} unavailable ({type(e).__name__}: {e}); continuing with rules")
        BACKEND_NOTE = f"{backend} unavailable ({type(e).__name__}: {str(e)[:160]}); rules used"
        return None
    if llm is None:
        BACKEND_NOTE = "no model configured (no ANTHROPIC_API_KEY / OPENAI_BASE_URL); rules used"
        return None
    if preflight:
        e = _preflight(llm)
        if e is not None:
            warn(f"{llm.name} did not answer ({type(e).__name__}: {str(e)[:160]}); continuing with rules")
            BACKEND_NOTE = f"{llm.name} did not answer the preflight request ({type(e).__name__}); rules used"
            return None
    if isinstance(llm, (AnthropicLLM, SessionLLM)):
        kind = type(llm)
        # the referee: a stronger model that checks every "contradicted" of the main one and reads figures
        # (PAPERAUDIT_REFEREE=none to switch it off; the same model as the main one means no referee)
        ref = os.environ.get("PAPERAUDIT_REFEREE", REFEREE_MODEL).strip()
        if ref and ref.lower() != "none" and ref != llm.model:
            try:
                llm.referee = Guarded(kind(ref))
            except Exception as e:
                warn(f"referee {ref} unavailable ({type(e).__name__}); none used")
        # the second opinion: a stronger model re-judges a claim the main one found backed only in part or not at all
        # while passages were found (PAPERAUDIT_SECOND=none to switch it off)
        sec = os.environ.get("PAPERAUDIT_SECOND", SECOND_MODEL).strip()
        if sec and sec.lower() != "none" and sec != llm.model:
            try:
                llm.second = Guarded(kind(sec))
            except Exception as e:
                warn(f"second opinion {sec} unavailable ({type(e).__name__}); none used")
    BACKEND_NOTE = f"{llm.name}" + (f" (referee {llm.referee.name})" if getattr(llm, "referee", None) else "")
    return Guarded(llm)


BACKEND_NOTE = ""


def _preflight(llm: LLM) -> Optional[Exception]:
    """None if the backend answers one tiny request. A refusal is an answer: the backend works."""
    try:
        llm.complete("Answer with the single word OK.", "ping", max_tokens=16)
    except ModelRefused:
        return None
    except Exception as e:
        return e
    return None


def _env_configured() -> bool:
    return any(os.environ.get(v) for v in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_BASE_URL",
                                           "OPENAI_API_KEY"))


def ollama_models(host: str | None = None, timeout: float = 1.5) -> Optional[list[str]]:
    """The models of a running Ollama server, or None if none answers within `timeout` seconds."""
    import requests

    try:
        r = requests.get(f"{OllamaLLM(model='-', host=host).host}/api/tags", timeout=(timeout, timeout))
        if r.status_code != 200:
            return None
        return [m.get("name") or m.get("model") or "" for m in r.json().get("models", [])]
    except Exception:
        return None


def _tag(name: str) -> str:
    """Ollama names a model "name:tag"; a bare name means ":latest"."""
    name = (name or "").strip()
    return name if ":" in name else f"{name}:latest"


def _ollama_auto(model: str | None) -> Optional[LLM]:
    """Ollama, only if a server is up AND has the model meant for this run installed: --model, else
    PAPERAUDIT_OLLAMA_MODEL, else the default model. Any other model the server happens to hold is never picked."""
    names = ollama_models()
    if not names:
        return None
    want = model or os.environ.get("PAPERAUDIT_OLLAMA_MODEL") or OllamaLLM().model
    have = {_tag(n): n for n in names if n}
    if _tag(want) not in have:
        warn(f"Ollama is running but {want!r} is not installed (set PAPERAUDIT_OLLAMA_MODEL or --model); not used")
        return None
    return OllamaLLM(have[_tag(want)])


AUTO_OLLAMA_TIMEOUT = 60.0  # seconds for the --llm auto preflight request, which is never retried


def _ollama_preflight(llm: LLM) -> Optional[Exception]:
    """The preflight with a short timeout and no retry: a stuck server costs a minute, not 3 x 900 s."""
    saved = (getattr(llm, "timeout", None), getattr(llm, "retries", None))
    llm.timeout, llm.retries = min(AUTO_OLLAMA_TIMEOUT, saved[0] or AUTO_OLLAMA_TIMEOUT), 0
    try:
        return _preflight(llm)
    finally:
        if saved[0] is not None:
            llm.timeout, llm.retries = saved


def _anthropic_profile(model: str | None) -> Optional[LLM]:
    """Claude with the SDK's own credentials (an `ant auth login` profile, ANTHROPIC_PROFILE, workload identity),
    or None at once, without any request, when the SDK finds none."""
    llm = AnthropicLLM(model)
    c = llm.client
    if not (getattr(c, "api_key", None) or getattr(c, "auth_token", None) or getattr(c, "credentials", None)):
        return None
    return llm


def _quick_preflight(llm: LLM) -> Optional[Exception]:
    """The preflight without the SDK's retries and with a short timeout: a dead profile costs seconds, not minutes."""
    client = getattr(llm, "client", None)
    with_options = getattr(client, "with_options", None)
    if not callable(with_options):
        return _preflight(llm)
    try:
        llm.client = with_options(max_retries=0, timeout=20.0)
    except Exception:
        return _preflight(llm)
    try:
        return _preflight(llm)
    finally:
        llm.client = client


def _auto_without_env(model: str | None, preflight: bool) -> Optional[LLM]:
    """--llm auto with no key in the environment: a running Ollama, then the Anthropic SDK profile, then rules.
    Each candidate that does not answer the preflight hands over to the next."""
    global BACKEND_NOTE
    tried = []
    for label, build, check in (("ollama", _ollama_auto, _ollama_preflight),
                                ("anthropic profile", _anthropic_profile, _quick_preflight)):
        try:
            llm = build(model)
        except Exception as e:
            tried.append(f"{label}: {type(e).__name__}")
            continue
        if llm is None:
            continue
        e = check(llm) if preflight else None
        if e is not None:
            warn(f"{llm.name} did not answer ({type(e).__name__}: {str(e)[:160]}); trying the next backend")
            tried.append(f"{llm.name} did not answer the preflight request ({type(e).__name__})")
            continue
        BACKEND_NOTE = f"{llm.name}"
        return Guarded(llm)
    BACKEND_NOTE = ("no model available (no ANTHROPIC_API_KEY / OPENAI_BASE_URL, no running Ollama, no Anthropic "
                    "SDK profile)" + (f"; {'; '.join(tried)}" if tried else "") + "; rules used")
    return None


def _build(backend: str, model: str | None) -> Optional[LLM]:
    if backend == "anthropic":
        return AnthropicLLM(model)
    if backend == "session":
        return SessionLLM(model)
    if backend == "ollama":
        return OllamaLLM(model)
    if backend in ("openai", "vllm"):
        return OpenAICompatLLM(model)
    if backend == "hf":
        return HFLLM(model)
    if backend == "auto":
        if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
            return AnthropicLLM(model)
        if os.environ.get("OPENAI_BASE_URL") or os.environ.get("OPENAI_API_KEY"):
            return OpenAICompatLLM(model)
        return None
    raise ValueError(f"unknown backend {backend!r}")
