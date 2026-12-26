"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_months import therapy_weeks
v = therapy_weeks("2 months")
check("b1_months", v is not None and abs(v - 8.7) < 0.1, f"'2 months' -> {v}; expected about 8.7 weeks")
from b2_decide import recommend
v = recommend({"P1": False, "P2": True, "P3": False, "P4": True})
check("b2_decide", v == "refer", f"uncovered diagnosis -> {v}; only a clinician may deny, so refer")
from b3_window import recent
v = recent(dt.date(2026, 6, 2), dt.date(2026, 12, 14))
check("b3_window", v is True, f"MRI 195 days ago counted as recent: {v}")
from b4_letter import clean
v = clean("Your request is Denied pending notes.")
check("b4_letter", v is False, f"a letter saying 'Denied' passed as clean: {v}")
