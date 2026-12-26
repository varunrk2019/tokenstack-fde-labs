"""Exercise 2 solution: the clinic replies to the request for information for P-1003 with notes showing 7 weeks of
physiotherapy. Re-run that case and show what changed, for the audit log."""
import json, os
import _path  # noqa: F401
import pa
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(HERE, "data", "extracted.json")))["P-1003"]
before = pa.recommend(pa.criteria(pa.Request(**d)))
d2 = dict(d, conservative_therapy="7 weeks")
after = pa.recommend(pa.criteria(pa.Request(**d2)))
print(f"P-1003 before: {before} (therapy {d['conservative_therapy']}); after new notes: {after} (therapy 7 weeks)")
print("audit: {'case': 'P-1003', 'event': 'new_documents', 'field': 'conservative_therapy', 'from': '3 weeks', 'to': '7 weeks', "
      f"'recommendation': '{before} -> {after}', 'decided_by': 'pending reviewer'}}")
