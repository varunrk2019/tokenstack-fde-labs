"""BUG 1: a tool for the Agents SDK. The model keeps sending the order id in the wrong shape."""
from agents import function_tool


@function_tool
def get_order(order_id) -> str:
    """Look up an order by id like ORD-1004."""
    return order_id
