"""Step 4. Recommend for every case. Three outcomes only: approve (a reviewer confirms), need more information, or refer
to a clinician. The system never denies: under this policy (P5) only a clinician may deny."""
import json, os, collections
import pa
HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "data", "extracted.json")))
recs = {}
for pid, d in data.items():
    checks = pa.criteria(pa.Request(**d)); recs[pid] = pa.recommend(checks)
    why = "; ".join(n.split()[0] for n, ok, _ in checks if ok is not True and not n.startswith("P3"))
    print(f"{pid}  {recs[pid]:9}  {('issues: ' + why) if why else ''}")
c = collections.Counter(recs.values())
print(f"\n{c['approve']} approve (a reviewer confirms), {c['need_info']} need information, {c['refer']} refer to a clinician")
json.dump(recs, open(os.path.join(HERE, "data", "recommendations.json"), "w"), indent=1)
