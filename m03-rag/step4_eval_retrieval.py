"""Step 4: measure retrieval with a golden set. Precision@K, Recall@K, hit rate and MRR.
Compares chunking strategies and k. No answering model is called, only embeddings."""
import json
from rag import Index, make_chunks

GOLD = [g for g in json.load(open("data/golden.json")) if g["docs"]]


def metrics(idx, k):
    p = r = hit = rr = 0.0
    for g in GOLD:
        hits = idx.search(g["q"], k)
        rel = [h["doc"] in g["docs"] for h in hits]
        p += sum(rel) / k                                    # of the k we returned, how many were relevant
        r += min(1.0, sum(rel) / max(len(g["docs"]), 1))     # did we get the relevant doc(s)
        hit += any(rel)
        first = next((i for i, x in enumerate(rel) if x), None)
        rr += 1 / (first + 1) if first is not None else 0      # 1 if the first hit is relevant, 1/2 if second...
    n = len(GOLD)
    return p / n, r / n, hit / n, rr / n


for name, kw in [("by section", dict(strategy="section")), ("fixed 200/0", dict(strategy="fixed", size=200, overlap=0)),
                 ("fixed 400/80", dict(strategy="fixed", size=400, overlap=80))]:
    idx = Index(make_chunks(**kw))
    print(f"\n{name}: {len(idx.chunks)} chunks")
    print(f"  {'k':>3s} {'P@k':>6s} {'R@k':>6s} {'hit':>6s} {'MRR':>6s}")
    for k in [1, 3, 5]:
        p, r, h, m = metrics(idx, k)
        print(f"  {k:>3d} {p:>6.2f} {r:>6.2f} {h:>6.2f} {m:>6.2f}")
print("\nP@k falls as k grows (more slots, still one relevant doc); recall and hit rate rise. Pick k on the curve.")
