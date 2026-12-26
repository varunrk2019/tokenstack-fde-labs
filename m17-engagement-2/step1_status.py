"""Step 1. The weekly status report: progress against plan, a red/amber/green status worked out by rule (not mood),
and the asks. Executives read the first three lines; make them count."""
PLAN = {"week": 5, "of": 10, "planned_pct": 50}
TASKS = [("access to three systems", 100), ("data mapping", 100), ("retrieval and tools", 70), ("drafting and guardrails", 40),
         ("evaluation set", 60), ("email integration", 0), ("security review", 30), ("pilot", 0)]
WEIGHTS = [9.2, 5.5, 6.3, 5.3, 4.2, 4.3, 6.2, 7.5]          # expected days from lab 16
RISKS = [("security review slipping", 4, 4), ("Hindi quality", 3, 3), ("LOS freshness unverified", 2, 5)]


def status(spi, top_risk):
    if spi < 0.8 or top_risk >= 20: return "RED"
    if spi < 0.95 or top_risk >= 12: return "AMBER"
    return "GREEN"


done = sum(w * p / 100 for (_, p), w in zip(TASKS, WEIGHTS)) / sum(WEIGHTS) * 100
spi = done / PLAN["planned_pct"]
top = max(p * i for _, p, i in RISKS)
st = status(spi, top)
print(f"Loan status assistant pilot, week {PLAN['week']} of {PLAN['of']}: {st}")
print(f"Progress {done:.0f}% done vs {PLAN['planned_pct']}% planned (schedule index {spi:.2f}). Top risk: security review slipping (score {top}).")
print("Ask: a date for the security review meeting this week, from the CISO office.\n")
for (name, p), w in zip(TASKS, WEIGHTS):
    bar = "#" * (p // 10) + "." * (10 - p // 10)
    print(f"  {name:26} {bar} {p:3}%")
print(f"""
How the status is set: schedule index = done / planned = {done:.1f} / {PLAN['planned_pct']} = {spi:.2f}.
Below 0.95 or a risk scored 12+ is AMBER; below 0.8 or 20+ is RED. A rule stops 'green until it's suddenly red'.""")
