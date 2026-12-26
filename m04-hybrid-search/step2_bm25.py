"""Step 2. BM25 from scratch, with the arithmetic printed for one word in one chunk."""
import math
from hybrid import BM25, chunks_with_meta, tokenize

bm = BM25(chunks_with_meta())
print(f"N = {bm.N} chunks, average length = {bm.avgdl:.1f} words (after removing stop words)\n")

print("1) IDF: rare words are worth more.  idf = ln(1 + (N - df + 0.5) / (df + 0.5))")
for w in ["sc-2210", "secureconnect", "vpn", "laptop", "it"]:
    if w in bm.df:
        n = bm.df[w]
        print(f"   {w:14s} df={n:2d}  idf = ln(1 + ({bm.N} - {n} + 0.5)/({n} + 0.5)) = {bm.idf[w]:.3f}")

print("\n2) TF saturation: the 5th mention adds far less than the 1st (k1=1.2, chunk of average length)")
for tf in range(1, 6):
    part = tf * (bm.k1 + 1) / (tf + bm.k1)
    print(f"   tf={tf}: {tf}*2.2/({tf}+1.2) = {part:.3f}")

q = "What does SC-2210 mean?"
print(f"\n3) Query words after cleaning: {tokenize(q)}")
i = next(i for i, c in enumerate(bm.chunks) if c["id"] == "error-codes#3")
w = "sc-2210"
tf, dl = bm.tf[i][w], len(bm.toks[i])
denom = tf + bm.k1 * (1 - bm.b + bm.b * dl / bm.avgdl)
print(f"   In error-codes#3: tf={tf}, length={dl}")
print(f"   length factor = 1 - 0.75 + 0.75*{dl}/{bm.avgdl:.1f} = {1 - bm.b + bm.b * dl / bm.avgdl:.3f}")
print(f"   weight = idf {bm.idf[w]:.3f} * {tf}*2.2 / ({tf} + 1.2*{(denom - tf) / bm.k1:.3f}) = {bm.weight(w, i):.3f}")
print(f"   full score of that chunk = {bm.score(q, i):.3f}\n")

print("4) Top 3 for the query:")
for x in bm.search(q, 3):
    print(f"   {x['id']:16s} {x['score']:7.3f}  {x['text'][:70]}")
