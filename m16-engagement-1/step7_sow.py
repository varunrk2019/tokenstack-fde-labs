"""Step 7. Write the statement of work from what you've learned, and check it for the usual traps: vague words,
acceptance without numbers, no out-of-scope list, no dependencies, no change process."""
from sow import render, lint

draft = {
    "title": "Loan status assistant pilot",
    "goal": "A robust, seamless AI assistant that makes support faster.",
    "in_scope": ["draft replies to status emails", "English and Hindi", "integrations as needed"],
    "out_scope": [],
    "deliverables": [("assistant", "it works well"), ("evaluation", "accuracy is good")],
    "dependencies": [],
    "assumptions": ["data is clean"],
    "timeline": "8 weeks", "price": "₹18,00,000 fixed", "change_control": "TBD",
}
fixed = {
    "title": "Loan status assistant pilot",
    "goal": "Agents send correct status replies faster, using drafts the assistant writes from LOS, documents and CRM.",
    "in_scope": ["draft replies to application-status emails for 10 agents in Pune", "English and Hindi",
                 "read-only access to LOS, document store and CRM", "evaluation set of 200 real questions, graded by agents"],
    "out_scope": ["sending replies without an agent", "loan decisions", "phone and chat channels", "other query types"],
    "deliverables": [("drafting assistant in the pilot email queue", "90% of 200 test questions are answered correctly (lower 95% bound at least 85%)"),
                     ("weekly report", "4 weekly reports compare first-reply time and handle time with the 6-hour and 9-minute baselines")],
    "dependencies": ["read access to the three systems by week 2", "2 agents for 3 hours a week to grade answers",
                     "a named approver for go/no-go"],
    "assumptions": ["data stays in India; we host in Mumbai", "the security review starts in week 1 and takes at most 3 weeks"],
    "timeline": "10 weeks from access granted (80% estimate from step 5)", "price": "₹18,00,000 fixed (example)",
    "change_control": "Any change in scope or a late dependency goes through a written change request with its effect on dates and price.",
}
for name, s in [("first draft", draft), ("after fixing", fixed)]:
    text = render(s); issues = lint(s, text)
    print(f"== {name}: {len(issues)} issues")
    for i in issues: print("   -", i)
print("\n" + render(fixed))
