class Limiter:
    def __init__(self, capacity=5, rate=1.0):
        self.capacity, self.rate = capacity, rate
        self.state = {}

    def allow(self, customer, now):
        tokens, last = self.state.get(customer, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)      # refill for the time that passed, capped
        if tokens >= 1:
            self.state[customer] = (tokens - 1, now); return True
        self.state[customer] = (tokens, now); return False
