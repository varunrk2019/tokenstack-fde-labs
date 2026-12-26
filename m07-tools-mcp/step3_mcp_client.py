"""Step 3. Call the tools directly as a client would, including the failures."""
import uuid
from mcp_util import run_with_session, text_of


async def calls(s):
    for name, args in [("get_order", {"order_id": "ORD-1002"}),
                       ("get_order", {"order_id": "1002"}),
                       ("refund_policy", {"topic": "damaged"}),
                       ("refund_policy", {"topic": "warranty"}),
                       ("create_refund_request", {"order_id": "ORD-1002", "amount": 9999, "reason": "damaged", "idempotency_key": "T2-a"}),
                       ("create_refund_request", {"order_id": "ORD-1002", "amount": 7999, "reason": "damaged", "idempotency_key": "T2-a"}),
                       ("create_refund_request", {"order_id": "ORD-1002", "amount": 7999, "reason": "damaged", "idempotency_key": "T2-a"})]:
        r = await s.call_tool(name, args)
        flag = "ERROR" if r.is_error else "ok   "
        print(f"{flag} {name}({args})\n      -> {text_of(r)[:150]}")


import os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "refund_requests.json")
if os.path.exists(f):
    os.remove(f)
run_with_session(calls)
print("\nErrors raised as ToolError reach the model with their message, so it can fix the call. Any other exception")
print("reaches it only as 'Error executing tool': the details stay in the server log, so internals never leak.")
print("The second identical request returns 'already filed': a retry is safe. Rs 9,999 on a Rs 7,999 order is refused by code.")
