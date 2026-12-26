"""BUG 1: collect order facts for the model from the customer's message."""
import json, re
import shop


def facts_for(message, customer_id):
    return [json.loads(shop.get_order(oid)) for oid in re.findall(r"ORD-\d+", message)]
