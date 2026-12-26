"""PROBLEM 6 (20 min). An AI assistant wrote this function. It looks fine and passes a quick try. Write tests that expose
its problems, then fix it. Spec: split a list of support tickets into batches for an LLM call, each batch at most
max_tokens (estimated as len(text) // 4 + 1), keeping ticket order, never dropping a ticket. A single ticket bigger
than max_tokens goes in a batch of its own and is flagged in `oversized`. Run: python3 -m pytest -q p6_review"""


def batch(tickets, max_tokens=1000):
    batches, cur, used, oversized = [], [], 0, []
    for t in tickets:
        n = len(t["text"]) // 4 + 1
        if used + n > max_tokens:
            batches.append(cur)
            cur, used = [], 0
        cur.append(t); used += n
    return batches, oversized
