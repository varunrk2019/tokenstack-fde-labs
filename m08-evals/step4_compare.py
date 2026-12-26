"""Step 4. Is v2 really better than v1? Count wins and losses on the same items, then a bootstrap interval."""
from evals import golden, run, check, paired_bootstrap

G = golden()
p1 = [int(check(G[i], run("v1")[i])["pass"]) for i in sorted(G)]
p2 = [int(check(G[i], run("v2")[i])["pass"]) for i in sorted(G)]
wins = sum(b > a for a, b in zip(p1, p2)); losses = sum(b < a for a, b in zip(p1, p2)); ties = len(p1) - wins - losses
print(f"v1 pass {sum(p1)}/30 = {sum(p1) / 30:.0%}    v2 pass {sum(p2)}/30 = {sum(p2) / 30:.0%}")
print(f"Item by item: v2 better on {wins}, worse on {losses}, same on {ties}")
d, lo, hi = paired_bootstrap(p1, p2)
print(f"Difference {d:+.1%}; 95% bootstrap interval {lo:+.1%} to {hi:+.1%}")
print("If the interval is above 0, v2 is better on items like these. If it crosses 0, collect more items before deciding.")
print("\nNow the costs. Quality isn't the only thing that changed:")
for name in ["v1", "v2"]:
    R = run(name)
    lat = sorted(r["latency_ms"] for r in R.values()); tok = [r["tokens"] for r in R.values()]
    print(f"   {name}: median latency {lat[len(lat) // 2]} ms, average tokens {sum(tok) / len(tok):.0f}")
print("Decide with all three: quality, latency, cost. Write the decision and the numbers down.")
