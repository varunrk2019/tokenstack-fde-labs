"""Exercise 1 solution: what buys more capacity, more KV memory or a bigger batch limit? Sweep both in the simulator."""
import _path  # noqa: F401
from gpusim import make_requests, simulate, summary

reqs = make_requests(3.0, 300)
print(f"{'KV tokens':>9} {'max batch':>9} {'tokens/s':>8} {'TTFT p95':>9}")
for kv in (40_000, 120_000, 240_000):
    for mb in (16, 64, 128):
        s = summary(simulate(reqs, kv_tokens=kv, max_batch=mb), 300)
        print(f"{kv:>9,} {mb:>9} {s['tok_s']:>8.0f} {s['ttft95']:>8.1f}s")
print("\n3 requests/s is more than this GPU can serve in every row; the point is which change moves throughput.")
print("With 40,000 tokens of KV only about 27 requests of 1,450 tokens fit, whatever the batch limit. Past that, this")
print("simulated GPU is limited by prefill time, not memory: each new 1,200-token prompt stalls the batch for 240 ms.")
print("Real engines split prefill into chunks for this reason (chunked prefill), and quantized KV caches buy room.")
