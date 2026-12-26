"""BUG 1: how many requests are in flight at once (Little's law)."""


def in_flight(rate_per_s, latency_ms):
    return rate_per_s * latency_ms
