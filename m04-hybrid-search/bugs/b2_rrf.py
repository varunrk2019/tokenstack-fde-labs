"""BUG 2: 'RRF' that adds raw scores instead of using ranks. BM25 scores (around 5) swamp cosine scores (around 0.4)."""
from collections import Counter


def buggy_rrf(scored_lists, k=60, top=4):
    """scored_lists: lists of (chunk_id, score), best first."""
    scores = Counter()
    for lst in scored_lists:
        for cid, s in lst:
            scores[cid] += s
    return [c for c, _ in sorted(scores.items(), key=lambda x: -x[1])[:top]]
