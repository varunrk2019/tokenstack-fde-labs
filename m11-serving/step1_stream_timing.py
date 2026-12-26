"""Step 1. The three numbers every serving conversation uses, measured on a real streaming endpoint:
time to first token (TTFT), tokens per second while streaming, and total time.
Works against Ollama on your laptop (default) or the course stand-in (LLM_BASE_URL)."""
import time
from common.llm import client, MODEL, BASE_URL

print(f"endpoint {BASE_URL}, model {MODEL}\n")
runs = []
for i in range(3):
    t0 = time.perf_counter(); first = None; chunks = 0
    stream = client.chat.completions.create(model=MODEL, stream=True, temperature=0,
                                            messages=[{"role": "user", "content": "Explain what an invoice is in about 150 words."}])
    for ev in stream:
        if ev.choices and ev.choices[0].delta.content:
            if first is None: first = time.perf_counter()
            chunks += 1
    end = time.perf_counter()
    runs.append((first - t0, chunks, end - t0, chunks / (end - first) if end > first else 0))
    print(f"run {i + 1}: TTFT {runs[-1][0] * 1000:6.0f} ms, {chunks} chunks in {runs[-1][2]:.2f} s, {runs[-1][3]:.0f} chunks/s after the first")
print("\nTTFT is mostly reading the prompt (prefill) plus any queue. Streaming speed is decode, one token per step.")
print("A user feels TTFT; your bill and GPU count depend on total tokens per second across all users (steps 2 to 4).")
print("On Ollama, chunks are roughly tokens. The stand-in sends one word per chunk with a 5 ms pause, so its numbers")
print("only show the method.")
