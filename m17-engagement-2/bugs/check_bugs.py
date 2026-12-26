"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_status import status
v = [status(1.06, 6), status(0.9, 6), status(0.7, 6)]
check("b1_status", v == ["GREEN", "AMBER", "RED"], f"on track / a bit behind / far behind -> {v}")
from b2_psi import psi
try:
    v = psi({"a": 0.7, "b": 0.3}, {"a": 0.5, "b": 0.3, "new": 0.2}); ok = v > 0.25; why = f"PSI {v:.3f} with a new category"
except Exception as e:
    ok, why = False, f"crashed or ignored the new category: {type(e).__name__}"
check("b2_psi", ok, why)
from b3_recover import time_to_recover
v = time_to_recover(9 * 60 + 58, 10 * 60 + 52, 11 * 60 + 9)
check("b3_recover", v == 71, f"{v} min; recovery counts from when it started, 09:58 to 11:09 = 71")
from b4_handover import ready
v = ready({"runbook": True, "on-call": True, "eval gate in their pipeline": True})
check("b4_handover", v is False, f"ready={v} with 'access removed' missing from the checklist")
