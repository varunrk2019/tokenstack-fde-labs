"""Step 4. Human in the loop: the graph pauses before any refund above Rs 5,000 and waits for a person."""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from graph import build_graph
import support

app = build_graph(MemorySaver())       # the checkpointer is what makes pausing possible

cfg = {"configurable": {"thread_id": "ticket-T2"}}
out = app.invoke({"ticket": "The smartphone in ORD-1002 arrived with a cracked screen!", "log": []}, cfg)
print("Run 1, T2 (Rs 7,999):")
for line in out["log"]:
    print("   ", line)
state = app.get_state(cfg)
print("   paused before:", state.next)
print("   question for the human:", out["__interrupt__"][0].value)
print("   refunds issued so far:", support.REFUNDS_ISSUED)

print("\nThe support lead approves. Resume the SAME thread with the answer:")
out = app.invoke(Command(resume={"approved": True, "by": "lead-anita"}), cfg)
for line in out["log"][-4:]:
    print("   ", line)
print("   reply:", out["reply"][:160])
print("   refunds issued:", support.REFUNDS_ISSUED)

cfg6 = {"configurable": {"thread_id": "ticket-T6"}}
app.invoke({"ticket": "The monitor in ORD-1006 is broken, the stand snapped in the box.", "log": []}, cfg6)
out = app.invoke(Command(resume={"approved": False, "by": "lead-anita"}), cfg6)
print("\nT6 (Rs 11,999), the lead says no:")
for line in out["log"][-3:]:
    print("   ", line)
print("   reply:", out["reply"][:160])
print("\nSmall refunds (T1, Rs 1,299) never pause. Try it: change the ticket and thread id above.")
