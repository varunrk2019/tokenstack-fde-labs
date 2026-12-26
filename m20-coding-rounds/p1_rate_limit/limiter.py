"""PROBLEM 1 (20 min). A token-bucket rate limiter per customer.
allow(customer, now) returns True if a request may go ahead. Each customer gets `capacity` tokens, refilled at
`rate` tokens per second, never above capacity. Each allowed request uses one token. `now` is seconds (a float).
Fill in allow(). Run: python3 -m pytest -q p1_rate_limit"""


class Limiter:
    def __init__(self, capacity=5, rate=1.0):
        self.capacity, self.rate = capacity, rate
        self.state = {}          # customer -> (tokens, last_time)

    def allow(self, customer, now):
        raise NotImplementedError
