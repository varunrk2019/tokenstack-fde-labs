"""One small wrapper around any OpenAI-compatible server.

Default: Ollama running on your laptop at http://localhost:11434/v1
Change with environment variables, for example:
    export LLM_MODEL=qwen2.5:7b          # a bigger local model
    export LLM_BASE_URL=http://localhost:8765/v1   # the stand-in test server
"""
import os, json, time
from openai import OpenAI

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("LLM_MODEL", "qwen2.5:3b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
client = OpenAI(base_url=BASE_URL, api_key=os.getenv("LLM_API_KEY", "ollama"))

USAGE = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "seconds": 0.0}


def chat(messages, tools=None, temperature=0.0, stop=None, json_mode=False, model=None):
    """Send messages, return the assistant message object (has .content and .tool_calls)."""
    kw = dict(model=model or MODEL, messages=messages, temperature=temperature)
    if tools:
        kw["tools"] = tools
    if stop:
        kw["stop"] = stop
    if json_mode:
        kw["response_format"] = {"type": "json_object"}
    t0 = time.time()
    r = client.chat.completions.create(**kw)
    USAGE["seconds"] += time.time() - t0
    USAGE["calls"] += 1
    if r.usage:
        USAGE["prompt_tokens"] += r.usage.prompt_tokens or 0
        USAGE["completion_tokens"] += r.usage.completion_tokens or 0
    return r.choices[0].message


def ask(prompt, system=None, **kw):
    """Shortcut: one prompt in, text out."""
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    return chat(msgs, **kw).content or ""


def ask_json(prompt, system=None, retries=1):
    """Ask for JSON. Parse it. If it is broken, show the model its error once and retry."""
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    for attempt in range(retries + 1):
        text = chat(msgs, json_mode=True).content or ""
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            msgs += [{"role": "assistant", "content": text},
                     {"role": "user", "content": f"That was not valid JSON ({e}). Reply with only the JSON object."}]
    return None


def embed(texts):
    """Turn a list of strings into a list of vectors."""
    r = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in r.data]


def usage_line():
    u = USAGE
    return (f"[{u['calls']} model calls, {u['prompt_tokens']} prompt tokens + "
            f"{u['completion_tokens']} output tokens, {u['seconds']:.1f}s]")


# ---- Ollama's own API (not the OpenAI-compatible one). It exposes timings and options like num_ctx.
import httpx
OLLAMA_URL = os.getenv("OLLAMA_URL", BASE_URL.replace("/v1", ""))


def ollama_chat(messages, options=None, format=None, model=None, timeout=300):
    """Returns Ollama's full JSON: message, prompt_eval_count, prompt_eval_duration (ns), eval_count, eval_duration (ns)..."""
    body = {"model": model or MODEL, "messages": messages, "stream": False, "options": options or {}}
    if format is not None:
        body["format"] = format
    r = httpx.post(f"{OLLAMA_URL}/api/chat", json=body, timeout=timeout)
    r.raise_for_status()
    return r.json()


def stream_chat(messages, model=None, **kw):
    """Yields text pieces as the model writes them (OpenAI-compatible streaming)."""
    s = client.chat.completions.create(model=model or MODEL, messages=messages, stream=True, temperature=0, **kw)
    for ch in s:
        if ch.choices and ch.choices[0].delta.content:
            yield ch.choices[0].delta.content
