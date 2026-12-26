"""BUG 3: the write tool trusts the amount the model sends."""


def create_request(order, amount, reason):
    if amount <= 0:
        raise ValueError("amount must be positive")
    return {"order_id": order["order_id"], "amount": amount, "reason": reason, "state": "waiting for approval"}
