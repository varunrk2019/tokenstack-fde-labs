"""Exercise 2 solution: a five-line update for the customer's executive sponsor. Numbers first, one ask, no jargon."""
d = dict(week=5, weeks=10, status="AMBER", done=53, planned=50, acc=(183, 200), risk="security review not yet scheduled",
         ask="a date for the security review this week", cost=65_140, budget=70_000)
print(f"""Week {d['week']} of {d['weeks']}: {d['status']}.
On plan: {d['done']}% of the work done against {d['planned']}% planned; drafts are right {d['acc'][0]} times in {d['acc'][1]} in testing.
Risk: the {d['risk']}; go-live moves a week for each week it slips.
Spend: ₹{d['cost']:,} of ₹{d['budget']:,} this month, one spike found and fixed.
Ask: {d['ask']}.""")
