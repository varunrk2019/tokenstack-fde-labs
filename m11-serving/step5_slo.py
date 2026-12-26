"""Step 5. SLOs and error budgets: turn 'it should be reliable' into numbers both sides can check."""
import random
from gpusim import pct

SLO_AVAIL = 0.995
month_min = 30 * 24 * 60
print(f"Availability SLO {SLO_AVAIL:.1%}: error budget = (1 - {SLO_AVAIL}) x {month_min:,} min = {(1 - SLO_AVAIL) * month_min:.0f} min a month")
for s in (0.99, 0.999, 0.9999):
    print(f"   at {s:.2%}: {(1 - s) * month_min:,.1f} min")

r = random.Random(4)
log = []
for day in range(30):
    for _ in range(2000):
        bad = r.random() < (0.002 if day != 17 else 0.04)            # day 18 had an incident
        log.append((day, bad, r.lognormvariate(0.6, 0.5) + (3 if bad else 0)))
errors = sum(b for _, b, _ in log)
print(f"\nA month of {len(log):,} requests: {errors:,} failed = {errors / len(log):.3%} (budget allows {1 - SLO_AVAIL:.1%})")
used = (errors / len(log)) / (1 - SLO_AVAIL)
print(f"budget used: {errors / len(log):.4f} / {1 - SLO_AVAIL:.4f} = {used:.0%}")
d17 = [x for x in log if x[0] == 17]
burn = (sum(b for _, b, _ in d17) / len(d17)) / (1 - SLO_AVAIL)
print(f"day 18 alone: error rate {sum(b for _, b, _ in d17) / len(d17):.1%}, a burn rate of {burn:.1f}x. At that rate the month's budget")
print(f"lasts 30 / {burn:.1f} = {30 / burn:.1f} days. Alert on burn rate, not single errors: a common pair is 14.4x over 1 hour")
print("(page someone now) and 6x over 6 hours (ticket for today). Day 18 at this rate trips the second one.")
lat = [l for _, b, l in log if not b]
p95 = pct(lat, 95)
print(f"\nLatency SLO 'p95 under 4 s for successful requests': measured p95 {p95:.2f} s -> {'met' if p95 <= 4 else 'missed'}.")
if p95 > 4:
    share = sum(l > 4 for l in lat) / len(lat)
    print(f"   {share:.1%} of successful requests took over 4 s; the target allows 5%. Find what's slow before promising 4 s.")
print("Write the SLO with its measurement: which requests count, from where it's measured, and over what window.")
