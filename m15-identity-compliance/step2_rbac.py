"""Step 2. The agent's tools are checked against the signed-in user's permissions, with deny by default and an
attribute rule (region). The model can ask for any tool; this code decides."""
from authz import can

users = {"meena (support, IN)": {"groups": ["support"], "region": "IN"},
         "ravi (support lead, IN)": {"groups": ["support_lead"], "region": "IN"},
         "anil (admin)": {"groups": ["admin"], "region": "IN"},
         "sara (support, EU)": {"groups": ["support"], "region": "EU"}}
order_in = {"id": "ORD-1002", "region": "IN"}
calls = [("get_order", order_in), ("create_refund", order_in), ("approve_refund", order_in), ("delete_customer", None)]
print(f"{'user':24} " + "  ".join(f"{t:16}" for t, _ in calls))
for name, u in users.items():
    cells = []
    for tool, res in calls:
        ok, why = can(u, tool, res); cells.append(f"{'yes' if ok else 'no':16}")
    print(f"{name:24} " + "  ".join(cells))
print("\nwhy sara can't read an Indian order:", can(users["sara (support, EU)"], "get_order", order_in)[1])
print("why anil can't approve refunds:     ", can(users["anil (admin)"], "approve_refund", order_in)[1])
print("""
Separation of duties: the person who requests a refund shouldn't approve it, and admins who manage accounts don't
get business powers by default. Unknown tools are denied. Show the customer this matrix and get it signed off.""")
