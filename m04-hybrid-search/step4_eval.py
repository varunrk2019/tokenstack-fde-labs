"""Step 4. Measure, don't guess: hit@3 and MRR per question type for each method."""
from hybrid import Hybrid, evaluate, load_golden

h, golden = Hybrid(), load_golden()
kinds = ["exact", "paraphrase", "normal", "all"]
print("hit@3 = share of questions with a right chunk in the top 3.  MRR = average of 1/rank of the first right chunk.\n")
print(f"{'method':14s}" + "".join(f"{k:>18s}" for k in kinds))
results = {}
for m in ["dense", "bm25", "rrf", "weighted"]:
    res = evaluate(lambda q: h.search(q, k=3, method=m), golden)
    results[m] = res
    print(f"{m:14s}" + "".join(f"   {res[k][0]:.2f} / {res[k][1]:.2f}   " for k in kinds))
n = results["dense"]
print("\n(each cell: hit@3 / MRR;  question counts: " + ", ".join(f"{k} {n[k][2]}" for k in kinds) + ")")

print("\nAlpha sweep for the weighted mix (all questions):")
for a in [0.0, 0.25, 0.5, 0.75, 1.0]:
    hit, mrr, _ = evaluate(lambda q: h.search(q, k=3, method="weighted", alpha=a), golden)["all"]
    print(f"   alpha={a:.2f}  hit@3={hit:.2f}  MRR={mrr:.2f}")
print("\nalpha=1 is dense only, alpha=0 is BM25 only. Pick alpha on part of the set and check it on the rest,")
print("or you are fitting to your own test.")
