"""Exercise 1 solution: a refund tool for the Agents SDK whose limits live in code, not in the prompt.
Over Rs 5,000 it doesn't refund: it returns 'needs approval' so a person decides (the LangGraph version is lab 5)."""
import json
import _path  # noqa: F401
from agents import function_tool
import shop

ISSUED = {}


def create_refund_impl(order_id: str, amount: int, idempotency_key: str) -> str:
    o = json.loads(shop.get_order(order_id))
    if "error" in o: return json.dumps(o)
    if amount <= 0 or amount > o["amount"]: return json.dumps({"error": f"amount must be 1 to {o['amount']}"})
    if amount > 5000: return json.dumps({"status": "needs_approval", "reason": "over Rs 5,000: a support lead must approve"})
    if idempotency_key in ISSUED: return json.dumps({"status": "already_issued", **ISSUED[idempotency_key]})
    ISSUED[idempotency_key] = {"order_id": order_id, "amount": amount}
    return json.dumps({"status": "issued", "order_id": order_id, "amount": amount})


create_refund = function_tool(create_refund_impl, name_override="create_refund")
for args in [("ORD-1001", 1299, "k1"), ("ORD-1001", 1299, "k1"), ("ORD-1002", 7999, "k2"), ("ORD-1004", 900, "k3")]:
    print(args, "->", create_refund_impl(*args))
print("\nThe model can ask for anything; the tool decides. Add it to the refunds agent from step 3.")
