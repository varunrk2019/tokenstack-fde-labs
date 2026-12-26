"""BUG 3: a circuit breaker that opens after 3 failures in a row."""


class Breaker:
    def __init__(self, fails=3, cool=30.0):
        self.fails, self.cool, self.n, self.opened = fails, cool, 0, None

    def allow(self, now):
        return self.opened is None

    def record(self, ok, now):
        if ok: self.n, self.opened = 0, None
        else:
            self.n += 1
            if self.n >= self.fails: self.opened = now
