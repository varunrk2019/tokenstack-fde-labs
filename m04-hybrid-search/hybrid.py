"""Keyword search (BM25), fusion (RRF and weighted) and the measuring code. No framework.
Dense search comes from rag.py, the same code as lab 3."""
import json, math, os, re
from collections import Counter
from rag import make_chunks, Index

HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "data", "meta.json")))
STOP = set("a an and are at be by can do does for from get got how i if in is it its me my of on or the to what when where which who will with you your".split())


def tokenize(text):
    """Lower-case words and numbers. A code like SC-2210 stays ONE token, so it can match exactly."""
    return [t for t in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()) if t not in STOP]


def chunks_with_meta():
    out = make_chunks("section")
    for c in out:
        c.update(META.get(c["doc"], {"team": "unknown", "audience": "staff"}))
    return out


class BM25:
    """score(q, d) = sum over query words t of  idf(t) * tf*(k1+1) / (tf + k1*(1 - b + b*len(d)/avg_len))"""

    def __init__(self, chunks, k1=1.2, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.toks = [tokenize(c["text"]) for c in chunks]
        self.tf = [Counter(t) for t in self.toks]
        self.N = len(chunks)
        self.avgdl = sum(len(t) for t in self.toks) / self.N
        self.df = Counter(w for t in self.toks for w in set(t))
        self.idf = {w: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for w, n in self.df.items()}
        self.vocab = {w: i for i, w in enumerate(sorted(self.df))}

    def weight(self, word, i):
        """How much one word in one chunk is worth. 0 if the word is not in the chunk."""
        tf = self.tf[i].get(word, 0)
        if not tf:
            return 0.0
        dl = len(self.toks[i])
        return self.idf[word] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl))

    def score(self, query, i):
        return sum(self.weight(w, i) for w in set(tokenize(query)))

    def search(self, query, k=4):
        scored = sorted(((self.score(query, i), i) for i in range(self.N)), reverse=True)
        return [dict(self.chunks[i], score=round(s, 3)) for s, i in scored[:k] if s > 0]

    # Sparse vectors for a vector database: the chunk side holds the BM25 weights, the query side holds 1 per word.
    # Their dot product is then exactly the BM25 score above.
    def sparse_doc(self, i):
        ws = {self.vocab[w]: self.weight(w, i) for w in self.tf[i]}
        idx = sorted(ws)
        return idx, [ws[j] for j in idx]

    def sparse_query(self, query):
        idx = sorted({self.vocab[w] for w in tokenize(query) if w in self.vocab})
        return idx, [1.0] * len(idx)


# ------------------------------------------------------------------ fusion
def rrf(ranked_lists, k=60, top=4, start=1):
    """Reciprocal rank fusion. Each list is chunk ids, best first. score = sum of 1/(k + rank).
    Only ranks matter, never the raw scores, so a cosine 0.8 and a BM25 12.4 can be mixed safely."""
    scores = Counter()
    for lst in ranked_lists:
        for r, cid in enumerate(lst, start=start):
            scores[cid] += 1 / (k + r)
    return [cid for cid, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:top]], scores


def minmax(d):
    if not d:
        return {}
    lo, hi = min(d.values()), max(d.values())
    return {k: (v - lo) / (hi - lo) if hi > lo else 1.0 for k, v in d.items()}


def weighted(dense_scores, sparse_scores, alpha=0.5, top=4):
    """Squash each score list to 0..1, then alpha*dense + (1-alpha)*sparse. A chunk missing from a list gets 0 there."""
    d, s = minmax(dense_scores), minmax(sparse_scores)
    combined = {c: alpha * d.get(c, 0) + (1 - alpha) * s.get(c, 0) for c in set(d) | set(s)}
    return [c for c, _ in sorted(combined.items(), key=lambda x: (-x[1], x[0]))[:top]], combined


class Hybrid:
    """Runs both searches over the same chunks and fuses them."""

    def __init__(self, chunks=None):
        self.chunks = chunks or chunks_with_meta()
        self.bm25 = BM25(self.chunks)
        self.dense = Index(self.chunks)
        self.by_id = {c["id"]: c for c in self.chunks}

    def dense_hits(self, q, k=20):
        return self.dense.search(q, k)

    def sparse_hits(self, q, k=20):
        return self.bm25.search(q, k)

    def search(self, q, k=4, method="rrf", alpha=0.5, rrf_k=60, pool=20):
        dh, sh = self.dense_hits(q, pool), self.sparse_hits(q, pool)
        if method == "dense":
            ids = [h["id"] for h in dh[:k]]
        elif method == "bm25":
            ids = [h["id"] for h in sh[:k]]
        elif method == "rrf":
            ids, _ = rrf([[h["id"] for h in dh], [h["id"] for h in sh]], k=rrf_k, top=k)
        else:
            ids, _ = weighted({h["id"]: h["score"] for h in dh}, {h["id"]: h["score"] for h in sh}, alpha, top=k)
        return [self.by_id[i] for i in ids]


# ------------------------------------------------------------------ measuring
def relevant(item, chunk):
    return chunk["id"] in item.get("chunks", []) or chunk["doc"] in item.get("docs", [])


def evaluate(search_fn, golden, k=3):
    """Returns {kind: (hit@k, MRR, n)}. Skips questions with no answer in the knowledge base."""
    rows = {}
    for item in golden:
        if item["kind"] == "unanswerable":
            continue
        hits = search_fn(item["q"])[:k]
        rank = next((r for r, h in enumerate(hits, 1) if relevant(item, h)), None)
        for kind in (item["kind"], "all"):
            rows.setdefault(kind, []).append(rank)
    return {kind: (sum(r is not None for r in rs) / len(rs), sum(1 / r for r in rs if r) / len(rs), len(rs)) for kind, rs in rows.items()}


def load_golden():
    return json.load(open(os.path.join(HERE, "data", "golden.json")))
