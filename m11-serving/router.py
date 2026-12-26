"""Fallback routing: timeouts, retries with backoff and jitter, and a circuit breaker. Plain Python, used by step 6."""
import random


class Breaker:
    """Closed: send traffic. After `fails` errors in a row: open, skip this backend for `cool` seconds. Then half-open: try one."""
    def __init__(self, fails=5, cool=30.0):
        self.fails, self.cool, self.n, self.opened = fails, cool, 0, None

    def allow(self, now):
        if self.opened is None: return True
        if now - self.opened >= self.cool: return True                # half-open: let one request test it
        return False

    def record(self, ok, now):
        if ok:
            self.n, self.opened = 0, None
        else:
            self.n += 1
            if self.n >= self.fails: self.opened = now


def backoff(attempt, base=0.2, cap=5.0, rng=random):
    """Exponential backoff with full jitter: wait a random time up to base x 2^attempt, never above cap."""
    return rng.uniform(0, min(cap, base * 2 ** attempt))


RETRYABLE = {429, 500, 502, 503, 504, "timeout"}
