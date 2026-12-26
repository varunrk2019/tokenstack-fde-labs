"""Step 3. Fusing two ranked lists: reciprocal rank fusion (RRF) by hand, then a weighted mix."""
from hybrid import Hybrid, rrf, weighted

h = Hybrid()
q = "SC-2201 when I connect to the VPN."
dh, sh = h.dense_hits(q, 5), h.sparse_hits(q, 5)
print(f"Q: {q}\n")
print("rank  dense (cosine)              bm25 (score)")
for r in range(5):
    a = f"{dh[r]['id']} ({dh[r]['score']})" if r < len(dh) else ""
    b = f"{sh[r]['id']} ({sh[r]['score']})" if r < len(sh) else ""
    print(f"{r + 1:>4}  {a:26s}  {b}")

top, scores = rrf([[x["id"] for x in dh], [x["id"] for x in sh]], k=60, top=5)
print("\nRRF with k=60: score = 1/(60 + rank in dense) + 1/(60 + rank in bm25); missing from a list adds 0")
dr = {x["id"]: r for r, x in enumerate(dh, 1)}
sr = {x["id"]: r for r, x in enumerate(sh, 1)}
for cid in top:
    parts = [f"1/(60+{l[cid]})" for l in (dr, sr) if cid in l]
    print(f"   {cid:16s} {' + '.join(parts):22s} = {scores[cid]:.5f}")

wtop, comb = weighted({x["id"]: x["score"] for x in dh}, {x["id"]: x["score"] for x in sh}, alpha=0.5, top=5)
print("\nWeighted, alpha=0.5: each list squashed to 0..1 (min-max), then 0.5*dense + 0.5*bm25")
for cid in wtop:
    print(f"   {cid:16s} {comb[cid]:.3f}")

print("\nWhy RRF is the usual default: it needs no tuning and ignores raw scores, which live on different")
print("scales. A weighted mix can win when you tune alpha on a golden set, and loses when you don't.")
