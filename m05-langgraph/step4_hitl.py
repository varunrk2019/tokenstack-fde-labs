"""Step 4. Human in the loop: the graph pauses before any refund above Rs 5,000 and waits for a person,
and checks who that person is."""
from langgraph.checkpoint.memory import MemorySaver
from approvals import approve, open_ticket
from graph import build_graph
import support

app = build_graph(MemorySaver())       # the checkpointer is what makes pausing possible

# In a real app these come from your sign-in, never from the request body
CUSTOMER = {"id": "C-02", "roles": []}
CLERK = {"id": "clerk-sam", "roles": ["support"]}
LEAD = {"id": "lead-anita", "roles": ["support", "refund_approver"]}
LEAD_AS_CUSTOMER = {"id": "C-02", "roles": ["refund_approver"]}          # a lead who shops here too

cfg = {"configurable": {"thread_id": "ticket-T2"}}
out = open_ticket(app, cfg, CUSTOMER, "The smartphone in ORD-1002 arrived with a cracked screen!")
print("Run 1, T2 (Rs 7,999):")
for line in out["log"]:
    print("   ", line)
state = app.get_state(cfg)
print("   paused before:", state.next)
print("   question for the human:", out["__interrupt__"][0].value)
print("   refunds issued so far:", support.REFUNDS_ISSUED)

print("\nWho may say yes?")
for who, user in [("the customer, on their own thread", CUSTOMER), ("a clerk without the role", CLERK), ("a lead, for their own refund", LEAD_AS_CUSTOMER)]:
    try: approve(app, cfg, user, True); print("   ", who, "-> PAID, this must never happen")
    except PermissionError as e: print(f"    {who}: refused ({e})")
print("   refunds issued so far:", support.REFUNDS_ISSUED)

print("\nThe support lead approves. The SAME thread resumes with the answer:")
out = approve(app, cfg, LEAD, True)
for line in out["log"][-4:]:
    print("   ", line)
print("   reply:", out["reply"][:160])
print("   refunds issued:", support.REFUNDS_ISSUED)

cfg6 = {"configurable": {"thread_id": "ticket-T6"}}
open_ticket(app, cfg6, {"id": "C-06", "roles": []}, "The monitor in ORD-1006 is broken, the stand snapped in the box.")
out = approve(app, cfg6, LEAD, False)
print("\nT6 (Rs 11,999), the lead says no:")
for line in out["log"][-3:]:
    print("   ", line)
print("   reply:", out["reply"][:160])
print("\nSmall refunds (T1, Rs 1,299) never pause. Try it: change the ticket and thread id above.")
