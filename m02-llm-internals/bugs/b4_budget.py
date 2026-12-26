"""BUG 4. Long answers get cut off mid-sentence whenever many documents are retrieved."""


def fit_documents(docs, window, fixed_tokens, reserve_for_answer, count=lambda s: len(s) // 4):
    """Return as many docs (in order) as fit next to the fixed part, leaving room for the answer."""
    room = window - fixed_tokens
    out, used = [], 0
    for d in docs:
        if used + count(d) > room: break
        out.append(d); used += count(d)
    return out
