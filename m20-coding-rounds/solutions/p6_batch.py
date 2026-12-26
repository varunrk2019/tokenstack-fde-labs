def batch(tickets, max_tokens=1000):
    batches, cur, used, oversized = [], [], 0, []
    for t in tickets:
        n = len(t["text"]) // 4 + 1
        if n > max_tokens:                                    # its own batch, flagged
            if cur: batches.append(cur); cur, used = [], 0
            batches.append([t]); oversized.append(t["id"]); continue
        if used + n > max_tokens and cur:                     # never push an empty batch
            batches.append(cur); cur, used = [], 0
        cur.append(t); used += n
    if cur: batches.append(cur)                               # the original dropped the last batch
    return batches, oversized
