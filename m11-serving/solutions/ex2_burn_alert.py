"""Exercise 2 solution: run burn-rate alerts hour by hour over a month and see when they fire."""
import random
import _path  # noqa: F401

SLO = 0.995; budget = 1 - SLO
r = random.Random(4)
hours = []
for h in range(720):
    bad_rate = 0.002 if not (408 <= h < 432) else 0.04          # the incident on day 18
    if 600 <= h < 602: bad_rate = 0.30                          # a short, sharp outage on day 26
    n = 83; bad = sum(r.random() < bad_rate for _ in range(n)); hours.append((n, bad))


def burn(window_end, size):
    w = hours[max(0, window_end - size + 1): window_end + 1]
    return (sum(b for _, b in w) / sum(n for n, _ in w)) / budget


fired = []
for h in range(720):
    if burn(h, 1) > 14.4: fired.append((h, "page (1 h > 14.4x)"))
    elif burn(h, 6) > 6: fired.append((h, "ticket (6 h > 6x)"))
first = {}
for h, kind in fired: first.setdefault(kind, []).append(h)
for kind, hs in first.items():
    print(f"{kind:20} fired in {len(hs)} hours, first at day {hs[0] // 24 + 1} {hs[0] % 24:02d}:00")
print("\nThe slow incident on day 18 raises a ticket; the sharp outage on day 26 pages within its first hour.")
print("Too many alerts? Raise thresholds or lengthen windows, and check how many of those hours a person had to act on.")
