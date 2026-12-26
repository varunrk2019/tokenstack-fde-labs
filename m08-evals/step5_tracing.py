"""Step 5. Tracing: record every step of every request (time, tokens, errors), then summarise. This is observability."""
import json, os, time
from evals import golden, span, TRACE, percentile, HERE
from common.llm import ask_json, USAGE

BOT = """Classify the ticket and write a reply. Categories: refund, late_delivery, damaged, account, payment_failed, other.
Reply with JSON only: {"category": "...", "reply": "two short sentences"}
Ticket: """
PRICE_IN, PRICE_OUT = 0.15, 0.60        # EXAMPLE prices in US$ per million tokens, for the arithmetic only

G = list(golden().values())[:10]
for g in G:
    with span("request", ticket_id=g["id"]) as req:
        with span("retrieve_order"):
            time.sleep(0.01)                 # stands in for a database call
        before = (USAGE["prompt_tokens"], USAGE["completion_tokens"])
        with span("model", model=os.getenv("LLM_MODEL", "qwen2.5:3b")) as m:
            out = ask_json(BOT + g["ticket"]) or {}
            m["attrs"].update(tokens_in=USAGE["prompt_tokens"] - before[0], tokens_out=USAGE["completion_tokens"] - before[1])
        req["attrs"]["category"] = out.get("category")
        req["attrs"]["correct"] = out.get("category") == g["category"]

path = os.path.join(HERE, "data", "traces.jsonl")
with open(path, "w") as f:
    for r in TRACE:
        f.write(json.dumps({k: v for k, v in r.items() if k != "start"}) + "\n")
reqs = [r for r in TRACE if r["name"] == "request"]
models = [r for r in TRACE if r["name"] == "model"]
lat = [r["ms"] for r in reqs]
tin = sum(r["attrs"]["tokens_in"] for r in models); tout = sum(r["attrs"]["tokens_out"] for r in models)
cost = tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT
print(f"{len(reqs)} requests traced -> data/traces.jsonl ({len(TRACE)} spans)")
print(f"latency p50 {percentile(lat, 50):.0f} ms, p95 {percentile(lat, 95):.0f} ms")
print(f"tokens in {tin}, out {tout};  example cost = {tin} / 1e6 x {PRICE_IN} + {tout} / 1e6 x {PRICE_OUT} = ${cost:.6f}")
print(f"per request ${cost / len(reqs):.7f};  x 100,000 requests a month = ${cost / len(reqs) * 100000:.2f}")
print(f"category correct {sum(r['attrs']['correct'] for r in reqs)}/{len(reqs)}; errors {sum(r['status'] != 'ok' for r in TRACE)}")
print("\nIn production, send the same spans to Langfuse, LangSmith or an OpenTelemetry backend instead of a file.")
