"""Exercise 1: add an 'escalate' path. Angry customers or legal words go straight to a human, before any decision."""
import _path
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
import graph as G

WORDS = ["lawyer", "legal", "consumer court", "fraud", "police"]


def escalate(s):
    return {"decision": {"action": "handoff", "amount": 0, "reason": "escalated to a human", "needs_approval": False},
            "log": ["escalate: sent to a senior agent"]}


def after_extract(s):
    return "escalate" if any(w in s["ticket"].lower() for w in WORDS) else "lookup"


g = StateGraph(G.Ticket)
for name, fn in [("extract", G.extract), ("escalate", escalate), ("lookup", G.lookup), ("decide", G.decide),
                 ("approval", G.approval), ("refund", G.refund), ("reply", G.reply)]:
    g.add_node(name, fn)
g.add_edge(START, "extract")
g.add_conditional_edges("extract", after_extract, ["escalate", "lookup"])
g.add_edge("escalate", "reply")
g.add_edge("lookup", "decide")
g.add_conditional_edges("decide", G.after_decide, ["approval", "refund"])
g.add_edge("approval", "refund"); g.add_edge("refund", "reply"); g.add_edge("reply", END)
app = g.compile(checkpointer=MemorySaver())

for i, t in enumerate(["ORD-1001 headphones, I changed my mind, return please",
                       "ORD-1002 phone cracked. If this isn't fixed today I'm going to consumer court."]):
    out = app.invoke({"ticket": t, "log": []}, {"configurable": {"thread_id": f"ex1-{i}"}})
    print(t[:60], "\n   ", out["log"])
print("\nThe escalation check is a keyword rule on purpose: cheap, explainable, and it runs before any money decision.")
