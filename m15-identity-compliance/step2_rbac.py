"""Step 2. The agent's tools are checked against the signed-in user's permissions, with deny by default and an
attribute rule (region), and nobody approves their own request. The model can ask for any tool; this code decides."""
from authz import can

users = {"meena (support, IN)": {"id": "meena", "groups": ["support"], "region": "IN"},
         "ravi (support lead, IN)": {"id": "ravi", "groups": ["support_lead"], "region": "IN"},
         "anil (admin)": {"id": "anil", "groups": ["admin"], "region": "IN"},
         "sara (support, EU)": {"id": "sara", "groups": ["support"], "region": "EU"}}
order_in = {"id": "ORD-1002", "region": "IN"}
by_meena = {**order_in, "requested_by": "meena"}                 # the refund request stores who asked
by_ravi = {**order_in, "requested_by": "ravi"}
calls = [("get_order", order_in), ("create_refund", order_in), ("approve_refund", by_meena), ("delete_customer", None)]
print(f"{'user':24} " + "  ".join(f"{t:16}" for t, _ in calls))
for name, u in users.items():
    cells = []
    for tool, res in calls:
        ok, why = can(u, tool, res); cells.append(f"{'yes' if ok else 'no':16}")
    print(f"{name:24} " + "  ".join(cells))
print("\nwhy sara can't read an Indian order:", can(users["sara (support, EU)"], "get_order", order_in)[1])
print("why anil can't approve refunds:     ", can(users["anil (admin)"], "approve_refund", order_in)[1])
ravi = users["ravi (support lead, IN)"]
print("ravi approves what meena asked for: ", can(ravi, "approve_refund", by_meena))
print("ravi approves what ravi asked for:  ", can(ravi, "approve_refund", by_ravi))
print("""
Separation of duties: ravi's role allows both asking and approving, so the role check alone isn't enough. The code also
compares who asked with who approves. Admins who manage accounts don't get business powers by default.
Unknown tools are denied. Show the customer this matrix and get it signed off.""")
