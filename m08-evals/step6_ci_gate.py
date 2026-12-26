"""Step 6. A regression gate for CI: the build fails if a change makes the agent worse. Exit code 1 = blocked."""
import json, os, sys
from evals import score, HERE

BASELINE = json.load(open(os.path.join(HERE, "data", "baseline.json")))
candidate = sys.argv[1] if len(sys.argv) > 1 else "v2"
_, s = score(candidate)
rules = [("forbidden phrases", s["forbidden"], "<=", BASELINE["max_forbidden"]),
         ("category accuracy", round(s["category_acc"], 3), ">=", BASELINE["min_category_acc"]),
         ("pass rate", round(s["pass_rate"], 3), ">=", round(BASELINE["pass_rate"] - BASELINE["allowed_drop"], 3))]
failed = False
print(f"Gate for run '{candidate}' against baseline (pass rate {BASELINE['pass_rate']:.0%}, allowed drop {BASELINE['allowed_drop']:.0%}):")
for name, val, op, lim in rules:
    ok = val <= lim if op == "<=" else val >= lim
    failed |= not ok
    print(f"   {'PASS' if ok else 'FAIL'}  {name}: {val} {op} {lim}")
print("BLOCKED: fix before merging" if failed else "OK to merge")
if failed and s["pass_rate"] > BASELINE["pass_rate"]:
    print("Note: this run is better on average and still blocked. One forbidden promise to a customer outweighs")
    print("a higher average. Fix that item, rerun, then merge.")
sys.exit(1 if failed else 0)
