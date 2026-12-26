"""Step 5. Estimate the pilot with three numbers per task (best, likely, worst), add them up properly, and quote a
date you'd hit 8 times out of 10, not the date everything goes right."""
import math

TASKS = [  # task, best, likely, worst (working days)
    ("access to LOS, documents, CRM", 3, 8, 20),
    ("data mapping and cleaning", 3, 5, 10),
    ("retrieval and tools", 4, 6, 10),
    ("reply drafting and guardrails", 3, 5, 9),
    ("evaluation set with agents", 2, 4, 7),
    ("email integration", 2, 4, 8),
    ("security review", 2, 5, 15),
    ("pilot with 10 agents, fixes", 5, 7, 12),
]
total_mean, total_var = 0, 0
print(f"{'task':32} best likely worst  expected")
for name, o, m, p in TASKS:
    e, sd = (o + 4 * m + p) / 6, (p - o) / 6
    total_mean += e; total_var += sd ** 2
    print(f"{name:32} {o:4} {m:6} {p:5} {e:9.1f}")
sd = math.sqrt(total_var)
likely_sum = sum(t[2] for t in TASKS)
print(f"\nsum of 'likely' guesses: {likely_sum} days (the trap: this is what people quote)")
print(f"expected total: {total_mean:.1f} days, spread (sd) {sd:.1f}")
print(f"80% confidence: {total_mean + 0.84 * sd:.0f} working days, about {(total_mean + 0.84 * sd) / 5:.0f} weeks")
print("""
The two widest tasks are access and the security review, and neither is engineering. Start both in week one,
and write in the statement of work that the dates move if access is late.""")
