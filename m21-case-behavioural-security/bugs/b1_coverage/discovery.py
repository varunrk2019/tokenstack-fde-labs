"""Shared logic for the discovery role-play: the customer answers only what you ask about."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
AREAS = ["users", "volume", "today", "data", "success", "risk", "integration", "constraints"]


def load(case_id):
    return next(c for c in json.load(open(os.path.join(HERE, "data", "cases.json"))) if c["id"] == case_id)


def answer(case, question):
    """Return (areas this question touched, the customer's reply)."""
    q = question.lower(); hit = []
    for a in AREAS:
        if any(k in q for k in case["facts"][a]): hit.append(a)
    if not hit: return [], "Hmm, I'm not sure what you mean. We just want it to work."
    return hit, " ".join(case["facts"][a + "_a"] for a in hit)


def coverage(touched):
    """touched: a list of areas, possibly with repeats. Returns (covered areas, missed areas, percent)."""
    covered = [a for a in AREAS if a in set(touched)]
    missed = [a for a in AREAS if a not in covered]
    return covered, missed, round(100 * len(touched) / len(AREAS))
