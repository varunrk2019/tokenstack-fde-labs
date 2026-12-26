"""Exercise 2: cost per GOOD answer. A cheaper prompt that fails more often can cost more per useful reply."""
import _path
from evals import run, score

PRICE_PER_M = 0.40          # EXAMPLE blended price, US$ per million tokens, for the arithmetic only
MONTHLY = 100_000
for name in ["v1", "v2"]:
    R = run(name); _, s = score(name)
    avg_tok = sum(r["tokens"] for r in R.values()) / len(R)
    per_req = avg_tok / 1e6 * PRICE_PER_M
    print(f"{name}: {avg_tok:.0f} tokens x ${PRICE_PER_M}/M = ${per_req:.6f} per request; x {MONTHLY:,} = ${per_req * MONTHLY:.2f}/month;"
          f" pass rate {s['pass_rate']:.0%} -> ${per_req / s['pass_rate']:.6f} per passing answer")
print("\nv2 costs more per request but less per passing answer. And every failed answer also costs a human agent's time,")
print("which is usually far more than the tokens.")
