"""The business side of the lab: orders, the policy, and the refund decision.
Money decisions are plain code here, not the model. The model only reads tickets and writes replies."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS = json.load(open(os.path.join(HERE, "data", "orders.json")))
POLICY_TEXT = open(os.path.join(HERE, "data", "policy.md")).read()
APPROVAL_LIMIT = 5000
SHIPPING_FEE = 99
REFUNDS_ISSUED = []          # stands in for the payments system; a real one needs an idempotency key


def get_order(order_id):
    return ORDERS.get((order_id or "").upper())


def policy_section(topic):
    m = re.search(rf"## {re.escape(topic)}\n(.*?)(?=\n## |\Z)", POLICY_TEXT, re.S)
    return m.group(1).strip() if m else "No such section."


def decide(order, issue):
    """Returns {action, amount, reason, needs_approval}. action is refund, credit, decline or handoff."""
    if order is None:
        return {"action": "handoff", "amount": 0, "reason": "order not found", "needs_approval": False}
    if order["status"] == "cancelled":
        return {"action": "decline", "amount": 0, "reason": "order was cancelled and already refunded", "needs_approval": False}
    if issue == "damaged":
        if order["days_since_delivery"] is not None and order["days_since_delivery"] <= 7:
            amt = order["amount"]
            return {"action": "refund", "amount": amt, "reason": "damaged on arrival, reported within 7 days", "needs_approval": amt > APPROVAL_LIMIT}
        return {"action": "decline", "amount": 0, "reason": "damage reported after 7 days", "needs_approval": False}
    if issue == "late":
        if order["days_late"] > 10:
            amt = SHIPPING_FEE + round(0.10 * order["amount"])
            return {"action": "credit", "amount": amt, "reason": f"{order['days_late']} days late: shipping Rs {SHIPPING_FEE} + 10% credit", "needs_approval": amt > APPROVAL_LIMIT}
        return {"action": "decline", "amount": 0, "reason": "not more than 10 days late yet", "needs_approval": False}
    if issue == "return":
        d = order["days_since_delivery"]
        if d is not None and d <= 30:
            amt = order["amount"]
            return {"action": "refund", "amount": amt, "reason": f"returned within 30 days ({d} days)", "needs_approval": amt > APPROVAL_LIMIT}
        return {"action": "decline", "amount": 0, "reason": "outside the 30-day return window; warranty applies", "needs_approval": False}
    return {"action": "handoff", "amount": 0, "reason": "not a refund question", "needs_approval": False}


def issue_refund(order_id, amount, key):
    """Pretend payment call. The key makes a retry safe: the same key never pays twice."""
    if any(r["key"] == key for r in REFUNDS_ISSUED):
        return "duplicate ignored"
    REFUNDS_ISSUED.append({"order_id": order_id, "amount": amount, "key": key})
    return "issued"
