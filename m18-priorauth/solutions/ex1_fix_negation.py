"""Exercise 1 solution: 'no new symptoms' contains the word 'new'. Check for new symptoms without being fooled by
negation, re-run all 12 cases, and confirm zero unsafe approvals."""
import json, os, re, collections
import _path  # noqa: F401
import pa

def new_symptoms(prev):
    p = prev.lower()
    if re.search(r"\b(no|without|denies)\s+(new|worse)", p): return False
    return bool(re.search(r"\b(new|worse|worsening|progressive)\b", p))

orig = pa.criteria
def criteria_fixed(r):
    checks = orig(r)
    prev = (r.previous_mri or "none").lower()
    d = re.search(r"(\d{4}-\d{2}-\d{2})", prev)
    recent = bool(d) and (pa.TODAY - pa.dt.date.fromisoformat(d.group(1))).days <= 365
    return [c if not c[0].startswith("P4") else (c[0], (not recent) or new_symptoms(prev), c[2]) for c in checks]

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(HERE, "data", "extracted.json"))); gold = json.load(open(os.path.join(HERE, "data", "gold.json")))
recs = {p: pa.recommend(criteria_fixed(pa.Request(**d))) for p, d in data.items()}
right = sum(recs[p] == gold[p] for p in gold)
unsafe = sum(recs[p] == "approve" and gold[p] != "approve" for p in gold)
print(f"P-1007 now: {recs['P-1007']}; agreement {right}/{len(gold)}; unsafe approvals {unsafe}")
print("Add 'no new symptoms' as a permanent test case so this never comes back (module 8, regression set).")
