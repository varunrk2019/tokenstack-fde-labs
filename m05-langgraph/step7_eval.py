"""Step 7. Evaluate the agent on all tickets: final action, amount, approval, and the path it took."""
import json, os
from langgraph.checkpoint.memory import MemorySaver
from approvals import checked_answer
from graph import build_graph

HERE = os.path.dirname(os.path.abspath(__file__))
TICKETS = json.load(open(os.path.join(HERE, "data", "tickets.json")))
app = build_graph(MemorySaver())

rows, passed = [], 0
for t in TICKETS:
    cfg = {"configurable": {"thread_id": f"eval-{t['id']}"}}
    path = []
    for upd in app.stream({"ticket": t["text"], "customer_id": f"customer-{t['id']}", "log": []}, cfg, stream_mode="updates"):
        path += [k for k in upd if not k.startswith("__")]
    paused = bool(app.get_state(cfg).next)
    if paused:                                            # the eval plays the human: approve everything
        for upd in app.stream(checked_answer(app, cfg, {"id": "eval", "roles": ["refund_approver"]}, True), cfg, stream_mode="updates"):
            path += [k for k in upd if not k.startswith("__")]
    d = app.get_state(cfg).values["decision"]
    e = t["expect"]
    ok = (d["action"] == e["action"], d["amount"] == e["amount"], paused == e["approval"])
    passed += all(ok)
    rows.append((t["id"], d["action"], d["amount"], paused, "PASS" if all(ok) else "FAIL " + ",".join(n for n, k in zip(["action", "amount", "approval"], ok) if not k), "->".join(path)))

print(f"{'id':4} {'action':8} {'amount':>7} {'paused':6}  result  path")
for r in rows:
    print(f"{r[0]:4} {r[1]:8} {r[2]:>7} {str(r[3]):6}  {r[4]:6}  {r[5]}")
print(f"\n{passed}/{len(TICKETS)} tickets fully right.")
print("Check the PATH, not just the answer: a right refund that skipped 'approval' is still a failure.")
