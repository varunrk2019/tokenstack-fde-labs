"""Step 6. The self-hosted model goes down for 10 minutes. Compare: no protection, retries only, and
retries + circuit breaker + fallback to a hosted API. Simulated, so it runs in a second."""
import random
from router import Breaker, backoff, RETRYABLE


def primary(now, rng):
    if 300 <= now < 900: return "timeout", 10.0                     # outage: every call hangs until the 10 s timeout
    return (200, 1.5) if rng.random() > 0.01 else (503, 0.2)


def secondary(now, rng):
    return (200, 2.5) if rng.random() > 0.005 else (500, 0.3)


def run(strategy, seed=2):
    rng = random.Random(seed); br = Breaker(fails=5, cool=30)
    ok = fail = fallback = 0; lat = []
    for k in range(3600):                                           # one request per second for an hour
        now = float(k); spent = 0.0; done = False
        for attempt in range(3 if strategy != "none" else 1):
            if strategy == "breaker+fallback" and not br.allow(now + spent):
                break
            code, t = primary(now + spent, rng); spent += t
            if strategy == "breaker+fallback": br.record(code == 200, now + spent)
            if code == 200: done = True; break
            if code not in RETRYABLE: break
            spent += backoff(attempt, rng=rng)
        if not done and strategy == "breaker+fallback":
            code, t = secondary(now + spent, rng); spent += t
            done = code == 200; fallback += 1
        ok += done; fail += not done; lat.append(spent)
    lat.sort()
    return ok, fail, fallback, lat[len(lat) // 2], lat[int(len(lat) * 0.95)]


print(f"{'strategy':18} {'ok':>5} {'failed':>6} {'used backup':>11} {'p50 s':>6} {'p95 s':>6}")
for s in ("none", "retries", "breaker+fallback"):
    ok, fail, fb, p50, p95 = run(s)
    print(f"{s:18} {ok:>5} {fail:>6} {fb:>11} {p50:>6.1f} {p95:>6.1f}")
print("\nRetries alone don't help during an outage: every retry waits for another 10 s timeout, so users wait about")
print("30 s and still fail. The breaker stops calling the dead backend after 5 failures, so most requests go")
print("straight to the backup. Check first that the customer allows data to go to the backup provider.")
