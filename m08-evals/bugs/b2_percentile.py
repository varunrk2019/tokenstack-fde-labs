"""BUG 2: a percentile that picks the wrong position, so p50 and p95 latency are reported too high."""


def percentile(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p / 100))]
