"""Step 7: prefix caching. Same long start to a prompt? The server can reuse work and answer faster.
Cloud APIs call this prompt caching and charge less for the cached part."""
from common.llm import ollama_chat

PREFIX = ("You are the support assistant for Northwind Logistics. Policies follow.\n" +
          "Policy clause: shipments delayed over 48 hours get a 10% credit. " * 120)


def run(question):
    r = ollama_chat([{"role": "system", "content": PREFIX}, {"role": "user", "content": question}], options={"temperature": 0, "num_ctx": 8192})
    ms = r.get("prompt_eval_duration", 0) / 1e6
    return r.get("prompt_eval_count"), ms


for i, q in enumerate(["What credit for a 3-day delay?", "Is a 30-hour delay credited?", "What credit for a 5-day delay?"]):
    n, ms = run(q)
    print(f"call {i+1}: prompt tokens evaluated {n}, prompt processing {ms:7.1f} ms")
print("\nCalls 2 and 3 share the long system prompt with call 1, so the server can reuse it:")
print("fewer tokens evaluated and less time. Keep the stable part first and the changing part last.")
