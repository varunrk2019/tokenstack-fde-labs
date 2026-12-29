"""Step 5. Checkpoints on disk: resume after a restart, and 'time travel' to re-run from an earlier step."""
import os, sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from approvals import approve, open_ticket
from graph import build_graph

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "checkpoints.db")
if os.path.exists(DB):
    os.remove(DB)
cfg = {"configurable": {"thread_id": "ticket-T6"}}

# Process 1: starts the ticket, pauses for approval, then "crashes" (we close everything)
conn = sqlite3.connect(DB, check_same_thread=False)
app = build_graph(SqliteSaver(conn))
open_ticket(app, cfg, {"id": "C-06", "roles": []}, "The monitor in ORD-1006 is broken, the stand snapped in the box.")
print("Process 1 paused before:", app.get_state(cfg).next, "- now the server restarts")
conn.close(); del app

# Process 2: a fresh graph object reads the same database and carries on
conn = sqlite3.connect(DB, check_same_thread=False)
app = build_graph(SqliteSaver(conn))
print("Process 2 sees the thread still waiting at:", app.get_state(cfg).next)
out = approve(app, cfg, {"id": "lead-ravi", "roles": ["refund_approver"]}, True)
print("Resumed and finished:", out["log"][-3:])

# Time travel: every step was saved. Go back to the checkpoint after 'lookup' and change the issue.
cfg1 = {"configurable": {"thread_id": "ticket-T1"}}
app.invoke({"ticket": "My headphones from ORD-1001 are fine but I changed my mind. Can I return them?", "log": []}, cfg1)
history = list(app.get_state_history(cfg1))
print(f"\nThread ticket-T1 has {len(history)} checkpoints (newest first):")
for h in history:
    print(f"   next={h.next!s:14} issue={h.values.get('issue')!s:8} decision={(h.values.get('decision') or {}).get('action')}")
before_decide = next(h for h in history if h.next == ("decide",))
fork = app.update_state(before_decide.config, {"issue": "damaged"})     # a new branch from that point
out = app.invoke(None, fork)                                             # None = continue from the checkpoint
print("\nAfter forking with issue=damaged:", out["log"][-3:])
print("'duplicate ignored': the replay reached the payment call again, and the idempotency key")
print("(order id + action) stopped a second payment. Replays and retries WILL re-run nodes; side effects need keys.")
print("Use this to debug ('what if the model had read the ticket differently?') and to replay a bad run.")
conn.close()
