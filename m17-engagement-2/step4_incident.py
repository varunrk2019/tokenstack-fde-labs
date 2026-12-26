"""Step 4. An incident, reconstructed from logs: when it started, when someone noticed, when it was fixed, how bad it
was, and a blameless write-up with actions that have owners and dates."""
import datetime as dt
LOG = [("09:58", "deploy", "prompt v14 released (shorter system prompt)"), ("10:02", "metric", "replies citing no source: 3% -> 21%"),
       ("10:40", "ticket", "agent reports two replies with the wrong EMI date"), ("10:52", "page", "on-call paged"),
       ("11:05", "action", "rolled back to prompt v13"), ("11:09", "metric", "replies citing no source back to 3%"),
       ("11:30", "action", "41 drafts from 10:00-11:05 re-checked; 6 wrong, none sent")]
start = dt.datetime.strptime("09:58", "%H:%M"); detect = dt.datetime.strptime("10:52", "%H:%M"); fix = dt.datetime.strptime("11:09", "%H:%M")
mins = lambda a, b: int((b - a).total_seconds() // 60)
print("timeline:")
for a, b, c in LOG:
    print(f"  {a}  {b:7} {c}")
print(f"\ntime to detect: {mins(start, detect)} min   time to recover: {mins(start, fix)} min (from start, not from the page)")
print("severity: SEV2: wrong information in drafts, caught by people before sending; no customer harm")
print("""
Blameless write-up (what, not who):
  cause: the shorter prompt dropped the instruction to cite a source; the eval gate tested accuracy, not citations
  why it took 54 minutes to notice: the 'no source' metric had no alert; an agent noticed first
  actions:
    1. add a citation check to the CI eval gate         owner: FDE        due: Jan 6
    2. alert when 'no source' passes 8% for 10 minutes  owner: platform   due: Jan 8
    3. canary prompt changes at 5% for one hour         owner: FDE        due: Jan 10""")
