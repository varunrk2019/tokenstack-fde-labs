"""BUG 2: decide whether a guardrail should stop the run, given the lab 9 injection score (3 or more = attack)."""


def tripwire(score, threshold=3):
    return score < threshold
