"""Step 3. A load test: fire requests at the endpoint with 1, 4 and 8 users at once and record latency percentiles.
The stand-in server handles one request at a time, so you'll see what a saturated server looks like. On Ollama, set
OLLAMA_NUM_PARALLEL=4 before 'ollama serve' and compare."""
import time
from concurrent.futures import ThreadPoolExecutor
from common.llm import client, MODEL
from gpusim import pct


def one(_):
    t0 = time.perf_counter()
    client.chat.completions.create(model=MODEL, temperature=0, max_tokens=60,
                                   messages=[{"role": "user", "content": "Where is my order ORD-1004? Answer in one line."}])
    return time.perf_counter() - t0


print(f"{'users':>5} {'requests':>8} {'req/s':>6} {'p50 ms':>7} {'p95 ms':>7}")
for users in (1, 4, 8):
    n = users * 6
    t0 = time.perf_counter()
    with ThreadPoolExecutor(users) as ex:
        lat = list(ex.map(one, range(n)))
    wall = time.perf_counter() - t0
    print(f"{users:>5} {n:>8} {n / wall:>6.1f} {pct(lat, 50) * 1000:>7.0f} {pct(lat, 95) * 1000:>7.0f}")
print("\nIf requests per second stays flat while latency grows with users, the server is the bottleneck and extra")
print("users only wait in its queue. Real tools for this: Locust, k6, or vLLM's own benchmark script.")
print("Always load test with realistic prompt and reply lengths: a 50-token test says little about 1,200-token prompts.")
