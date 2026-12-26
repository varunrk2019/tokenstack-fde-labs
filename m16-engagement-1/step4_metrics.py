"""Step 4. Success criteria that can be checked: a baseline, a target, how it's measured, and enough examples to tell
the difference. Worked: how many test cases do you need?"""
import math


def n_for_margin(p, margin, z=1.96):
    return math.ceil(z * z * p * (1 - p) / margin ** 2)


def wilson(correct, n, z=1.96):
    p = correct / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


print("Vague: 'make support faster'. Checkable:")
for metric, base, target, how in [
    ("first-reply time", "6 hours", "under 15 minutes for 80% of status queries", "email timestamps, weekly"),
    ("answer accuracy", "n/a", "at least 90% correct on a 200-question test set", "agents grade blind, monthly"),
    ("agent handle time", "9 min", "under 5 min with drafts", "ticketing system, before vs after"),
    ("wrong-customer data shown", "n/a", "zero", "audit log check on every reply")]:
    print(f"  {metric:26} baseline {base:8} target {target:44} measured by {how}")

print("\nHow many test questions to measure accuracy near 85%?")
for m in (0.10, 0.05, 0.03):
    print(f"  within ±{m:.0%}: {n_for_margin(0.85, m)} questions")
print("\nIs 92 right out of 100 enough to claim 'at least 90%'?")
for c, n in [(92, 100), (184, 200), (460, 500), (189, 200), (180, 200)]:
    lo, hi = wilson(c, n)
    print(f"  {c}/{n} = {c / n:.1%}, 95% range {lo:.1%} to {hi:.1%} -> at least 90%? {'yes' if lo >= 0.90 else 'not yet'}; at least 85%? {'yes' if lo >= 0.85 else 'no'}")
print("\nSo a target of 'at least 90%' needs 189 of 200 right (94.5%) to prove. Write targets you can\n"
      "check: for example 90% observed on 200 questions with the lower 95% bound at least 85%.")
print("\nAgree the test set and the grading rules before you build, so nobody moves the goalposts later, including you.")
