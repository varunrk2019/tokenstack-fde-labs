"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_reducer import build as b1
out = b1().invoke({"log": []})
check("b1_reducer", out["log"] == ["a ran", "b ran"], f"log = {out['log']}; both nodes should be there")

from b2_guard import choose_next
cases = [(("writer", 1, ""), "writer"), (("refund_now", 1, ""), None), (("orders", 6, ""), "FINISH")]
bad = []
for (args, want) in cases:
    got = choose_next(*args)
    if want is None:
        if got not in ["orders", "policy", "writer", "FINISH"]: bad.append(f"{args[0]!r} -> {got!r} (not a worker)")
    elif got != want: bad.append(f"{args} -> {got!r}, want {want!r}")
check("b2_guard", not bad, "; ".join(bad) or "unknown choices fall back and turn 6 finishes")

import b3_side_effect as b3
b3.PAYMENTS.clear()
app = b3.build(MemorySaver()); cfg = {"configurable": {"thread_id": "x"}}
app.invoke({"amount": 7999}, cfg); app.invoke(Command(resume={"approved": True}), cfg)
check("b3_side_effect", b3.PAYMENTS == [7999] or b3.PAYMENTS == [], f"payments = {b3.PAYMENTS}; must not pay twice (pay after approval, in its own node)")

from b4_thread import config_for
a, b = config_for("T2", "C-02"), config_for("T6", "C-06")
check("b4_thread", a["configurable"]["thread_id"] != b["configurable"]["thread_id"], f"T2 thread {a['configurable']['thread_id']!r}, T6 thread {b['configurable']['thread_id']!r}")
