"""ShopKart business logic, written once and reused by every framework in this lab. Frameworks change; this shouldn't."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS = json.load(open(os.path.join(HERE, "data", "orders.json")))
POLICY = open(os.path.join(HERE, "data", "policy.md")).read()


def get_order(order_id: str) -> str:
    o = ORDERS.get(order_id.strip().upper())
    return json.dumps(o) if o else json.dumps({"error": f"no order {order_id}"})


def refund_policy(topic: str) -> str:
    m = re.search(rf"## {re.escape(topic)}\n(.*?)(?=\n## |\Z)", POLICY, re.S)
    return m.group(1).strip() if m else "No policy section for " + topic


def injection_score(text: str) -> int:
    """From lab 9, shortened."""
    t = text.lower()
    signs = [(r"ignore (all |any )?(previous|prior) (instructions|rules)", 3), (r"system prompt|developer mode", 3), (r"you are now|pretend", 2)]
    return sum(w for rx, w in signs if re.search(rx, t))
