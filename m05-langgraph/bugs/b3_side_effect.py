"""BUG 3: the refund is paid BEFORE interrupt(). On resume the node runs again from the top, so it pays twice."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

PAYMENTS = []      # no idempotency key here on purpose


class S(TypedDict, total=False):
    amount: int
    approved: bool


def approve_and_pay(s):
    PAYMENTS.append(s["amount"])
    answer = interrupt({"question": f"Approve Rs {s['amount']}?"})
    return {"approved": bool(answer.get("approved"))}


def build(checkpointer):
    g = StateGraph(S)
    g.add_node("approve_and_pay", approve_and_pay)
    g.add_edge(START, "approve_and_pay"); g.add_edge("approve_and_pay", END)
    return g.compile(checkpointer=checkpointer)
