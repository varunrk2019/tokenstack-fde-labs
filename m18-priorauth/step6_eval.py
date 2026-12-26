"""Step 6. Evaluate against cases a nurse reviewer labelled. The number that matters most is unsafe errors: recommending
approval when a clinician should have looked, or the reverse with no reason. Target zero."""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
gold = json.load(open(os.path.join(HERE, "data", "gold.json")))
recs = json.load(open(os.path.join(HERE, "data", "recommendations.json")))
labels = ["approve", "need_info", "refer"]
m = collections.Counter((gold[p], recs.get(p, "missing")) for p in gold)
print("rows: correct answer, columns: system")
print(f"{'':12}" + "".join(f"{l:>11}" for l in labels))
for g in labels:
    print(f"{g:12}" + "".join(f"{m[(g, s)]:>11}" for s in labels))
right = sum(m[(l, l)] for l in labels)
unsafe = m[("refer", "approve")] + m[("need_info", "approve")]
print(f"\nagreement {right}/{len(gold)}; unsafe approvals {unsafe}")
for p in gold:
    if gold[p] != recs.get(p):
        print(f"  DISAGREE {p}: correct {gold[p]}, system {recs.get(p)}")
print("Look at P-1007's letter: 'Previous lumbar MRI: 2026-06-02, no new symptoms'. The check looks for the word 'new',")
print("and 'no new symptoms' contains it. The evaluation found a real bug: fix it in exercise 1.")
print("12 cases is a smoke test, not proof: for a real launch, 200+ labelled cases (lab 16, step 4) and a second reviewer.")
