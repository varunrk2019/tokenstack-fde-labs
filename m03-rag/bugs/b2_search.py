"""BUG 2. Search keeps returning the longest, most rambling chunks, even when a short chunk is a perfect match."""


def search(query_vec, chunk_vecs, k=2):
    """chunk_vecs: list of (chunk_id, vector). Returns the k best ids."""
    scored = [(sum(a * b for a, b in zip(query_vec, v)), cid) for cid, v in chunk_vecs]
    scored.sort(reverse=True)
    return [cid for s, cid in scored[:k]]
