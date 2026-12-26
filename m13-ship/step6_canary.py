"""Step 6. Roll out a new version to a small share of traffic first (a canary), compare it with the current version,
and promote or roll back by rule. Simulated hour by hour so you can see the rule work."""
import math, random

HOURLY = 20_000 // 24          # requests per hour
STAGES = [0.05, 0.25, 0.50, 1.00]
HOURS_PER_STAGE = 6


def worse(e_new, n_new, e_old, n_old, z_limit=2.33):
    """One-sided two-proportion z-test: is the new error rate higher than chance would explain (about 99% sure)?"""
    p = (e_new + e_old) / (n_new + n_old)
    se = math.sqrt(p * (1 - p) * (1 / n_new + 1 / n_old)) or 1e-9
    return (e_new / n_new - e_old / n_old) / se > z_limit


def rollout(new_error, old_error=0.010, seed=2, min_requests=100):
    r = random.Random(seed)
    for share in STAGES[:-1]:
        n_new = n_old = e_new = e_old = 0
        for _ in range(HOURS_PER_STAGE):
            k = int(HOURLY * share)
            n_new += k; e_new += sum(r.random() < new_error for _ in range(k))
            n_old += HOURLY - k; e_old += sum(r.random() < old_error for _ in range(HOURLY - k))
        if n_new >= min_requests and worse(e_new, n_new, e_old, n_old):      # decide once per stage, not every hour
            return f"ROLLED BACK at {share:.0%}: new {e_new}/{n_new} = {e_new / n_new:.1%} vs old {e_old}/{n_old} = {e_old / n_old:.1%}"
        print(f"   stage {share:>4.0%}: new {e_new}/{n_new} = {e_new / n_new:.2%}, old {e_old}/{n_old} = {e_old / n_old:.2%} -> next stage")
    return "PROMOTED to 100%"


if __name__ == "__main__":
    print("A good release (same 1% error rate):"); print("  ", rollout(0.010))
    print("\nA bad release (6% errors):"); print("  ", rollout(0.060))
    print("\nA slightly worse release (1.8% errors):"); print("  ", rollout(0.018))
    print("\nThe rule decides once per stage. Checking every hour and stopping at the first bad hour raises false alarms:")
    print("with 18 looks instead of 3, a good release gets rolled back far more often (try it: exercise 1).")

    p1, p2 = 0.010, 0.018
    n = (1.96 + 0.84) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
    print(f"\nWhy the small drop survived two stages, worked: telling 1.0% from 1.8% errors reliably needs about")
    print(f"   (1.96 + 0.84)^2 x (0.0099 + 0.0177) / 0.008^2 = {n:,.0f} requests on each side.")
    print(f"   At 5% of {HOURLY} an hour that's {n / (HOURLY * 0.05):.0f} hours. Small canaries catch big breakages fast;")
    print("   small quality drops need the eval gate (step 5) and the drift checks from lab 8.")
