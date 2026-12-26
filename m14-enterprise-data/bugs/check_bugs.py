"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_date import parse as pdate
try: d = pdate("03/11/2026")
except Exception as e: d = e
check("b1_date", d == date(2026, 11, 3), f"'03/11/2026' parsed as {d}; in this export it means 3 November")

from b2_amount import parse as pamt
try: a = pamt("1,23,456.00")
except Exception as e: a = type(e).__name__
check("b2_amount", a == 123456.0, f"'1,23,456.00' -> {a}")

from b3_watermark import changed_since
first, wm = changed_since([("A", 10), ("B", 11)], 0)
late = [("A", 10), ("B", 11), ("C", 11)]                 # C committed after the first read, with the same timestamp
second, _ = changed_since(late, wm)
seen = {r[0] for r in first} | {r[0] for r in second}
check("b3_watermark", "C" in seen, f"rows ever picked up: {sorted(seen)}")

from b4_sqlguard import allowed
tests = {"SELECT COUNT(*) FROM orders": True, "SELECT 1; DELETE FROM orders": False, "select * from orders; drop table customers": False}
got = {q: allowed(q) for q in tests}
check("b4_sqlguard", got == tests, f"{ {q[:28]: v for q, v in got.items()} }")
