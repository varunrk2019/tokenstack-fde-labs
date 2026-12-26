"""Step 6. What 'build an agent in 60 minutes' interviews grade, as a checklist you can score your own lab against.
Built from published candidate reports; weights are a reasonable guess, not any company's official rubric."""
RUBRIC = [("clarified the task and success criteria first", 15), ("simple design first; agent only where needed", 15),
          ("tools with clear schemas and validation", 15), ("limits: steps, repeats, budget, timeouts", 10),
          ("grounding: citations checked against what was read", 10), ("handles empty or bad results", 10),
          ("a few eval cases, run before claiming it works", 15), ("explains trade-offs and what's next", 10)]
mine = {0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 0.5, 7: 1}          # this lab: eval cases are thin
score = sum(w * mine[i] for i, (_, w) in enumerate(RUBRIC))
for i, (what, w) in enumerate(RUBRIC):
    print(f"  {'+' if mine[i] == 1 else '~'} {what:55} {w * mine[i]:4.1f}/{w}")
print(f"\nthis lab scores {score:.1f}/100. The weak spot: only one test question per agent. Add five each (exercise 1).")
print("In the interview, say the eval plan out loud even if there's no time to finish it.")
