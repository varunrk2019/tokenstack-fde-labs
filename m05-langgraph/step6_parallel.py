"""Step 6. Fan-out with Send: triage a batch of tickets in parallel, then gather the results. Plus streaming."""
import json, operator, os
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from graph import extract, lookup, decide

TICKETS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "tickets.json")))


class Batch(TypedDict):
    tickets: list
    results: Annotated[list, operator.add]       # each parallel branch adds one result


def fan_out(s):
    return [Send("triage_one", {"id": t["id"], "text": t["text"]}) for t in s["tickets"]]


def triage_one(item):
    st = {"ticket": item["text"]}
    for fn in (extract, lookup, decide):
        st.update(fn(st))
    d = st["decision"]
    return {"results": [{"id": item["id"], "action": d["action"], "amount": d["amount"], "needs_approval": d["needs_approval"]}]}


def summarise(s):
    return {}


g = StateGraph(Batch)
g.add_node("triage_one", triage_one)
g.add_node("summarise", summarise)
g.add_conditional_edges(START, fan_out, ["triage_one"])
g.add_edge("triage_one", "summarise")
g.add_edge("summarise", END)
app = g.compile()

print("Streaming updates as each branch finishes:")
final = []
for update in app.stream({"tickets": TICKETS, "results": []}, stream_mode="updates"):
    for node, val in update.items():
        if val and val.get("results"):
            r = val["results"][0]; final.append(r)
            print(f"   {node}: {r['id']} -> {r['action']} Rs {r['amount']}{'  (needs approval)' if r['needs_approval'] else ''}")
total = sum(r["amount"] for r in final if r["action"] in ("refund", "credit"))
waiting = [r["id"] for r in final if r["needs_approval"]]
print(f"\n{len(final)} tickets, Rs {total:,} to pay out, waiting for a lead: {waiting}")
print("Order of results can differ run to run: branches run in parallel. Sort before you compare.")
