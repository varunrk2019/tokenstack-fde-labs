"""Step 4. How many GPUs? Little's law plus the capacity knee from step 2, worked for the ShopKart volume."""
import math
from gpusim import make_requests, simulate, summary

DAY = 20_000
PEAK = 3.0                                     # busiest hour vs average, from the customer's traffic graphs
avg = DAY / 86_400
peak = avg * PEAK
print(f"average arrival rate = {DAY:,} / 86,400 s = {avg:.3f} requests/s; at {PEAK:.0f}x peak = {peak:.2f} requests/s")
lat = 6.0
print(f"Little's law: requests in flight = arrival rate x time in system = {peak:.2f} x {lat:.0f} s = {peak * lat:.1f} at once\n")

TTFT_SLO = 1.0
best = 0
for rate in (0.5, 1.0, 1.5, 2.0, 2.5):
    s = summary(simulate(make_requests(rate, 300)), 300)
    ok = s["ttft95"] <= TTFT_SLO
    if ok: best = rate
    print(f"   one GPU at {rate:.1f} req/s: TTFT p95 {s['ttft95']:.2f} s {'meets' if ok else 'misses'} the {TTFT_SLO:.0f} s target")
safe = best * 0.7
gpus = math.ceil(peak / safe)
print(f"\nOne GPU meets the target up to {best:.1f} req/s. Plan at 70% of that ({safe:.2f}) for headroom.")
print(f"GPUs for the peak = ceil({peak:.2f} / {safe:.2f}) = {gpus}; add one so a GPU can fail or be upgraded: {gpus + 1} in total.")
print("With 2 GPUs at example $0.80/hour: 2 x 0.80 x 730 = $1,168 a month, similar to the mid API in lab 10 step 1.")
