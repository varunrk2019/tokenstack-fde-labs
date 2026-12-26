"""Exercise 1 solution: check post-incident actions. Every action needs an owner, a due date and a way to verify it's
done; 'be more careful' is not an action."""
import datetime as dt
TODAY = dt.date(2027, 1, 12)
ACTIONS = [("add a citation check to the CI eval gate", "FDE", dt.date(2027, 1, 6), "done", "gate fails on a draft with no source"),
           ("alert when 'no source' passes 8% for 10 minutes", "platform", dt.date(2027, 1, 8), "open", "test alert fired in staging"),
           ("be more careful with prompt changes", "", None, "open", ""),
           ("canary prompt changes at 5% for one hour", "FDE", dt.date(2027, 1, 10), "open", "")]
VAGUE = ("careful", "better", "more attention", "try to")
for what, owner, due, state, verify in ACTIONS:
    issues = []
    if not owner: issues.append("no owner")
    if not due: issues.append("no due date")
    elif state != "done" and due < TODAY: issues.append(f"overdue since {due}")
    if not verify: issues.append("no way to verify")
    if any(v in what for v in VAGUE): issues.append("not an action")
    print(f"{'OK  ' if not issues else 'FIX '} {what}" + (f"  <- {', '.join(issues)}" if issues else ""))
