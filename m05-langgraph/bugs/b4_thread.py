"""BUG 4: every customer shares one conversation thread, so one customer's paused refund leaks into another's."""


def config_for(ticket_id, customer_id):
    return {"configurable": {"thread_id": "support"}}
