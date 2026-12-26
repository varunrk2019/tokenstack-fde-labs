"""Step 2. Why serving engines batch, and why 'continuous' batching (vLLM, SGLang, recent llama.cpp) wins.
Simulated GPU: requests arrive at random; compare static batches (wait, run together, finish together) with
continuous batching (join and leave at every step)."""
from gpusim import make_requests, simulate, summary

SECONDS = 300
print(f"{'req/s':>5} {'mode':11} {'tokens/s':>8} {'TTFT p95':>9} {'latency p50':>11} {'p95':>7}")
for rate in (0.5, 1, 2, 3, 4):
    reqs = make_requests(rate, SECONDS)
    for mode in ("static", "continuous"):
        s = summary(simulate(reqs, mode), SECONDS)
        print(f"{rate:>5} {mode:11} {s['tok_s']:>8.0f} {s['ttft95']:>8.1f}s {s['p50']:>10.1f}s {s['p95']:>6.1f}s")
    print()
print("Static batching makes everyone wait for the longest reply in the batch, so TTFT jumps to many seconds.")
print("Continuous batching keeps TTFT under a second until the GPU is full (about 2 requests/s here, ~550 tokens/s).")
print("Past that point the queue grows without limit: latency explodes, throughput stops rising. That knee is your capacity.")
