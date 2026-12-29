"""The support graph used from step 4 on:
   extract -> lookup -> decide -> [approval, only if over Rs 5,000] -> refund -> reply
The model is used twice: to read the ticket (JSON) and to write the reply. Everything with money is code."""
import operator
from typing import Annotated, Optional, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from common.llm import ask, ask_json
import support


class Ticket(TypedDict, total=False):
    ticket: str
    customer_id: str                         # who asked, from the sign-in; approvals.py compares it with the approver
    order_id: Optional[str]
    issue: str
    order: Optional[dict]
    decision: dict
    approved: Optional[bool]
    approver: Optional[str]
    refund_status: str
    reply: str
    log: Annotated[list, operator.add]       # reducer: each node's list is APPENDED, not overwritten


EXTRACT = """Extract the support ticket fields. Reply with JSON only:
{"order_id": "ORD-1234 or null", "issue": "damaged | late | return | other"}
Ticket: """

WRITE = """Write the reply to the customer in 2 or 3 friendly sentences. State the decision exactly as given,
including the amount. Do not promise anything else.
Decision: """


def extract(s):
    d = ask_json(EXTRACT + s["ticket"]) or {}
    issue = d.get("issue") if d.get("issue") in ("damaged", "late", "return", "other") else "other"
    return {"order_id": d.get("order_id"), "issue": issue, "log": [f"extract: {d.get('order_id')}, {issue}"]}


def lookup(s):
    o = support.get_order(s.get("order_id"))
    return {"order": o, "log": [f"lookup: {'found' if o else 'not found'}"]}


def decide(s):
    d = support.decide(s.get("order"), s["issue"])
    return {"decision": d, "log": [f"decide: {d['action']} Rs {d['amount']} ({d['reason']})"]}


def approval(s):
    """Pauses the graph. Whatever comes back with Command(resume=...) becomes `answer`, and this node believes it.
    So only approvals.py may resume it, after checking who is answering.
    Keep side effects AFTER interrupt(): on resume, this node runs again from its first line."""
    d = s["decision"]
    answer = interrupt({"question": f"Approve {d['action']} of Rs {d['amount']} for {s['order_id']}?", "reason": d["reason"]})
    ok = bool(answer.get("approved"))
    return {"approved": ok, "approver": answer.get("by"), "log": [f"approval: {'yes' if ok else 'no'} by {answer.get('by')}"]}


def refund(s):
    d = s["decision"]
    if d["action"] not in ("refund", "credit") or (d["needs_approval"] and not s.get("approved")):
        return {"refund_status": "none", "log": ["refund: nothing paid"]}
    status = support.issue_refund(s["order_id"], d["amount"], key=f"{s['order_id']}:{d['action']}")
    return {"refund_status": status, "log": [f"refund: Rs {d['amount']} {status}"]}


def reply(s):
    d = s["decision"]
    if d["action"] in ("refund", "credit") and s.get("refund_status") == "none":
        line = f"A support lead reviewed your request and could not approve the Rs {d['amount']} {d['action']} at this time."
    elif d["action"] == "refund":
        line = f"We have refunded Rs {d['amount']} for order {s['order_id']}."
    elif d["action"] == "credit":
        line = f"We have added Rs {d['amount']} to your account for the delay on order {s['order_id']}."
    elif d["action"] == "decline":
        line = f"We can't refund order {s['order_id']} because the {d['reason']}."
    else:
        line = "I've passed your message to a colleague who will reply within one working day."
    text = ask(WRITE + line)
    return {"reply": text, "log": ["reply: written"]}


def after_decide(s):
    return "approval" if s["decision"]["needs_approval"] else "refund"


def build_graph(checkpointer=None):
    g = StateGraph(Ticket)
    for name, fn in [("extract", extract), ("lookup", lookup), ("decide", decide), ("approval", approval), ("refund", refund), ("reply", reply)]:
        g.add_node(name, fn)
    g.add_edge(START, "extract")
    g.add_edge("extract", "lookup")
    g.add_edge("lookup", "decide")
    g.add_conditional_edges("decide", after_decide, ["approval", "refund"])
    g.add_edge("approval", "refund")
    g.add_edge("refund", "reply")
    g.add_edge("reply", END)
    return g.compile(checkpointer=checkpointer)
