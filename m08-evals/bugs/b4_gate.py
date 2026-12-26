"""BUG 4: the gate only looks at the average pass rate, so a run that makes a forbidden promise still merges."""


def gate(run_scores, baseline):
    return run_scores["pass_rate"] >= baseline["pass_rate"] - baseline["allowed_drop"]
