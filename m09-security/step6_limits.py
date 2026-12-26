"""Step 6. Unbounded consumption: one user (or a looping agent) can burn your budget. Rate limits and cost caps, worked."""
import time


class TokenBucket:
    """Each user gets `rate` requests per second on average, with bursts up to `burst`."""
    def __init__(self, rate, burst):
        self.rate, self.burst, self.tokens, self.t = rate, burst, burst, 0.0

    def allow(self, now):
        self.tokens = min(self.burst, self.tokens + (now - self.t) * self.rate); self.t = now
        if self.tokens >= 1:
            self.tokens -= 1; return True
        return False


b = TokenBucket(rate=0.5, burst=5)              # 1 request every 2 s on average, 5 at once
times = [0.0] * 8 + [4.0, 4.1, 10.0]
res = [b.allow(t) for t in times]
print("A script fires 8 requests at t=0, then 2 at t=4 s, then 1 at t=10 s:")
print("   allowed:", ["yes" if r else "no" for r in res])
print("   8 at once: 5 pass (the burst), 3 refused. By t=4 s, 4 x 0.5 = 2 tokens refilled: both pass.\n")

PRICE = 0.002                                     # EXAMPLE: US$ per request on average
cap_user, cap_day = 0.50, 200.0
print("Daily caps, worked (example prices):")
print(f"   per user: ${cap_user} / ${PRICE} = {cap_user / PRICE:.0f} requests a day")
print(f"   whole app: ${cap_day} / ${PRICE} = {cap_day / PRICE:,.0f} requests a day")
print("   An agent stuck in a loop at 1 call a second for a night (10 h) = 36,000 calls = $72, unless a cap stops it.")
print("\nAlso cap: max output tokens per call, max steps per agent run (lab 5), max input size, and alert at 80% of budget.")
