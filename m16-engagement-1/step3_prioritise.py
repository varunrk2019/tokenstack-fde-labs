"""Step 3. A customer lists five ideas. Score each on value, feasibility and risk, and pick a pilot that is valuable,
doable in weeks with data you can actually get, and safe to get wrong."""
IDEAS = [  # name, value 1-5, data ready 1-5, integration effort 1-5 (5 = easy), risk if wrong 1-5 (5 = harmful)
    ("Application status answers", 4, 4, 3, 2),
    ("Auto-approve small loans", 5, 3, 2, 5),
    ("Summarise call recordings", 3, 2, 3, 2),
    ("Draft replies for agents to send", 4, 4, 4, 1),
    ("Collections calls by voice bot", 5, 2, 1, 4),
]
print(f"{'idea':34} value feas  risk  score")
rows = []
for name, value, data, effort, risk in IDEAS:
    feas = (data + effort) / 2
    score = value * feas / risk
    rows.append((score, name, value, feas, risk))
for score, name, value, feas, risk in sorted(rows, reverse=True):
    print(f"{name:34} {value:5} {feas:5.1f} {risk:5} {score:6.1f}")
print("""
'Draft replies for agents to send' wins: a person checks every reply, so a wrong draft costs a minute, not a customer.
'Auto-approve small loans' has the most value and the most risk: a regulated decision. A good second phase, after
the pilot has earned trust and the lender's risk team has signed off. Write the scores down with the customer;
the conversation matters more than the formula.""")
