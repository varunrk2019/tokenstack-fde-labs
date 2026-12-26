"""Step 6. Keep the agent portable: the app calls a logical model through a gateway; providers sit in config.
Here provider 1 is down on purpose (nothing listens on port 9), so the gateway falls back to provider 2."""
import os
import gateway
from common.llm import BASE_URL, MODEL

gateway.configure({
    "fast": [("customer-vLLM (down)", "http://127.0.0.1:9/v1", "qwen2.5-7b"), ("local endpoint", BASE_URL, MODEL)],
})
r = gateway.chat("fast", [{"role": "user", "content": "Say OK."}], temperature=0)
print(f"answered by: {r['provider']} in {r['seconds']} s; tried and failed first: {r['errors']}")
print(f"text: {r['text']}\n")
print("Portable design, layer by layer:")
for layer, choice in [("business logic", "plain Python you own (shop.py)"), ("tools", "MCP servers (lab 7), usable by any framework"),
                      ("model access", "a gateway with logical names and fallbacks"), ("orchestration", "the framework: the easiest part to replace"),
                      ("evals and traces", "your golden set and OpenTelemetry-style spans (lab 8)")]:
    print(f"   {layer:18} {choice}")
