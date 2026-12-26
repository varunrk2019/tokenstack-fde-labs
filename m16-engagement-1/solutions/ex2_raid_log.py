"""Exercise 2 solution: a RAID log (risks, assumptions, issues, dependencies) scored and sorted, with owners. Review it
with the customer every week; it's how surprises become plans."""
import datetime as dt

TODAY = dt.date(2026, 12, 23)
RAID = [  # kind, item, probability 1-5, impact 1-5, owner, due, status
    ("R", "security review takes longer than 3 weeks", 4, 4, "customer CISO office", dt.date(2027, 1, 15), "open"),
    ("R", "Hindi replies weaker than English", 3, 3, "FDE", dt.date(2027, 1, 30), "open"),
    ("A", "LOS status field is up to date within 1 hour", 2, 5, "customer LOS team", dt.date(2027, 1, 8), "unverified"),
    ("I", "CRM sandbox has no Hindi test data", 5, 2, "customer CRM admin", dt.date(2026, 12, 20), "open"),
    ("D", "read access to the document store", 3, 5, "customer IT", dt.date(2026, 12, 18), "waiting"),
    ("D", "2 agents for grading, 3 hours a week", 2, 3, "support head", dt.date(2027, 1, 6), "agreed"),
]
print(f"{'':2} {'score':>5}  {'item':48} {'owner':22} due")
for kind, item, p, i, owner, due, status in sorted(RAID, key=lambda r: -(r[2] * r[3])):
    late = " LATE" if due < TODAY and status not in ("agreed", "done") else ""
    print(f"{kind:2} {p * i:5}  {item:48} {owner:22} {due}{late}")
print("""
Two items are late and both belong to the customer: raise them in this week's meeting with their dates attached,
and note in the change log that our dates move with them. The unverified assumption about LOS freshness gets a
test this week: if it's false, answers will be wrong in a way no prompt can fix.""")
