"""Step 7. After launch: watch for drift and unhappy users, and pick conversations for people to review."""
import random
from collections import Counter

rnd = random.Random(3)
CATS = ["refund", "late_delivery", "damaged", "account", "payment_failed", "other"]
days = []
for day in range(1, 8):
    n = 150
    mix = [0.25, 0.2, 0.15, 0.15, 0.15, 0.1]
    if day >= 5:                                       # a UPI outage starts on day 5
        mix = [0.2, 0.15, 0.1, 0.1, 0.35, 0.1]
    cats = rnd.choices(CATS, mix, k=n)
    down = sum(rnd.random() < (0.30 if c == "payment_failed" and day >= 5 else 0.08) for c in cats)
    days.append((day, Counter(cats), down, n))

print("day  payment_failed share   thumbs-down rate")
base_share = sum(d[1]["payment_failed"] for d in days[:4]) / sum(d[3] for d in days[:4])
base_down = sum(d[2] for d in days[:4]) / sum(d[3] for d in days[:4])
for day, c, down, n in days:
    share, rate = c["payment_failed"] / n, down / n
    alerts = []
    if share > 2 * base_share: alerts.append("DRIFT: payment tickets doubled")
    if rate > 1.5 * base_down: alerts.append("QUALITY: thumbs-down up 50%+")
    print(f"{day:>3}  {share:>18.0%}   {rate:>15.0%}   {' | '.join(alerts)}")
print(f"\nBaseline (days 1-4): payment share {base_share:.0%}, thumbs-down {base_down:.0%}")
total = sum(d[3] for d in days)
print(f"Human review sample: 5% of {total} = {round(0.05 * total)} conversations a week, plus every thumbs-down on payments.")
print("Each reviewed failure becomes a new golden item, so the next prompt change is tested against it.")
