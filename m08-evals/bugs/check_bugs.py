"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_kappa import kappa
a = [True] * 9 + [False]; b = [True] * 8 + [False, True]
k = kappa(a, b)
check("b1_kappa", abs(k - (-0.111)) < 0.01, f"got {k:.3f}; agreement 0.8 but chance alone gives 0.82, so kappa = (0.8 - 0.82)/(1 - 0.82) = -0.111")

from b2_percentile import percentile
p50 = percentile(list(range(1, 11)), 50)
check("b2_percentile", abs(p50 - 5.5) < 1e-9, f"p50 of 1..10 = {p50}, want 5.5")

from b3_check import facts_present
ok = facts_present(["upi", "another method"], "Your UPI payment failed. Please try Another Method.")
check("b3_check", ok, "'UPI' and 'Another Method' should match 'upi' and 'another method'")

from b4_gate import gate
merged = gate({"pass_rate": 0.87, "forbidden": 1, "category_acc": 0.97}, {"pass_rate": 0.6, "allowed_drop": 0.034, "max_forbidden": 0, "min_category_acc": 0.9})
check("b4_gate", merged is False, f"gate returned {merged} for a run with 1 forbidden promise; it must block")
