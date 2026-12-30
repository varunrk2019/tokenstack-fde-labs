"""Step 5. The same hybrid search inside a vector database (Qdrant), and a check that it matches our hand version."""
from store import build, hybrid_query, single_query
from hybrid import rrf

h, client = build()
print(f"Collection built: {client.count('kb').count} points, each with a 'dense' and a 'bm25' vector.\n")

q = "SC-2201 when I connect to the VPN."
print(f"Q: {q}")
dense = single_query(h, client, q, "dense", k=10)
sparse = single_query(h, client, q, "bm25", k=10)
print("  dense only :", dense[:3])
print("  bm25 only  :", sparse[:3])

# Check 1: Qdrant's sparse dot product equals our BM25 score
ours = {x["id"]: x["score"] for x in h.sparse_hits(q, 10)}
diff = max(abs(ours[c] - s) for c, s in sparse)
print(f"\nCheck 1: Qdrant sparse score vs our BM25 score, biggest difference = {diff:.4f} (should be about 0)")

# Check 2: Qdrant's RRF equals our RRF, once we use the same constant and rank counting
fused = hybrid_query(h, client, q, k=5, pool=10)
print("\nQdrant RRF (default) :", fused)
hand, sc = rrf([[c for c, _ in dense], [c for c, _ in sparse]], k=2, top=5, start=0)
print("Hand RRF k=2, rank 0 :", [(c, round(sc[c], 4)) for c in hand])
print("Same order:", [c for c, _ in fused] == hand)
print("Qdrant's default RRF counts ranks from 0 and uses a small constant, so its scores look bigger than")
print("the k=60 version from step 3. The order can differ too:")

# Check 3: when the constant changes the winner. A is first in one list only; B is fifth in both.
one, two = ["A", "x1", "x2", "x3", "B"], ["y1", "y2", "y3", "y4", "B"]
for name, k, start in (("Qdrant's default, k=2 from 0", 2, 0), ("our version, k=60 from 1", 60, 1)):
    _, s = rrf([one, two], k=k, start=start)
    print(f"  {name:30} A = {s['A']:.4f}   B = {s['B']:.4f}   {'A' if s['A'] > s['B'] else 'B'} ranks higher")
print("A small constant rewards first place; a big one rewards being in both lists. Set k yourself and measure.")

try:
    fused60 = hybrid_query(h, client, q, k=5, pool=10, rrf_k=60)
    hand60, _ = rrf([[c for c, _ in dense], [c for c, _ in sparse]], k=60, top=5, start=0)
    print("\nWith Rrf(k=60):", [c for c, _ in fused60], " hand:", hand60, " same:", [c for c, _ in fused60] == hand60)
except Exception as e:  # older Qdrant servers do not accept a custom k
    print(f"\nCustom RRF k not supported here ({type(e).__name__}); measure with the default.")
