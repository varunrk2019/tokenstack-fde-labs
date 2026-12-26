"""Exercise 1: tune the RRF constant and the candidate pool, on half the questions, then check on the other half."""
import _path
from hybrid import Hybrid, evaluate, load_golden

h = Hybrid()
g = [x for x in load_golden() if x["kind"] != "unanswerable"]
tune, test = g[0::2], g[1::2]           # every other question, so both halves have every kind
best = None
print("Tuning on", len(tune), "questions:")
for k in [1, 10, 60, 200]:
    for pool in [5, 10, 20]:
        hit, mrr, _ = evaluate(lambda q: h.search(q, 3, "rrf", rrf_k=k, pool=pool), tune)["all"]
        print(f"   rrf_k={k:3d} pool={pool:2d}  hit@3={hit:.2f}  MRR={mrr:.3f}")
        if best is None or mrr > best[0]:
            best = (mrr, k, pool)
_, k, pool = best
hit, mrr, _ = evaluate(lambda q: h.search(q, 3, "rrf", rrf_k=k, pool=pool), test)["all"]
print(f"\nBest on tuning half: rrf_k={k}, pool={pool}. On the held-out half: hit@3={hit:.2f}, MRR={mrr:.3f}")
print("If the held-out number is much worse than the tuning number, you tuned to noise. With 28 questions, one")
print("question is worth 1/14 = 0.07 of hit@3 on each half, so small differences mean nothing.")
