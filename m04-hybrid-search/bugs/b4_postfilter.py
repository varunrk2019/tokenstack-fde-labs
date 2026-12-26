"""BUG 4: permission filter applied AFTER taking the top k. The contractor gets fewer than k results."""


def buggy_search_for(ranked_chunks, allowed, k=4):
    """ranked_chunks: every chunk, best first. allowed(chunk) -> bool."""
    top = ranked_chunks[:k]
    return [c for c in top if allowed(c)]
