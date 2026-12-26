"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_payback import payback_months
v = payback_months(30_00_000, 5_88_600, 2_14_260)
check("b1_payback", abs(v - 8.01) < 0.05, f"payback {v:.1f} months; expected 8.0 once running costs are counted")
from b2_pert import expected
v = expected(3, 8, 20)
check("b2_pert", abs(v - 9.17) < 0.01, f"expected {v:.2f} days; the likely value should count four times")
from b3_sample import n_for_margin
v = n_for_margin(0.85, 0.05)
check("b3_sample", v == 196, f"{v} questions for +/-5% around 85%; expected 196")
from b4_lint import unmeasurable
v = unmeasurable([("assistant v2", "it works well"), ("report", "4 weekly reports")])
check("b4_lint", v == ["assistant v2"], f"flagged {v}; expected ['assistant v2']")
