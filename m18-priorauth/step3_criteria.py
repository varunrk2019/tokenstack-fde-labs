"""Step 3. Check each policy criterion in code, with the evidence from the letter. The model extracted the facts;
code applies the rules, because rules must give the same answer every time."""
import json, os
import pa
HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "data", "extracted.json")))
for pid in ["P-1003", "P-1006", "P-1007", "P-1011"]:
    r = pa.Request(**data[pid])
    print(f"{pid}:")
    for name, ok, ev in pa.criteria(r):
        mark = "yes" if ok is True else ("NOT DOCUMENTED" if ok is None else "no")
        print(f"   {name:38} {mark:15} evidence: {ev}")
print("\n'2 months' becomes 8.7 weeks (2 x 52 / 12); 'four weeks' becomes 4. A red flag (P3) waives the six-week rule.")
