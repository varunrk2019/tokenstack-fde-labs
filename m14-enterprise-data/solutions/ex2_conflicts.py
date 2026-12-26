"""Exercise 2 solution: two systems disagree about the same customer. Decide which source wins for each field
(a 'system of record' table agreed with the customer), and log every conflict for a person to review."""
import _path  # noqa: F401

SYSTEM_OF_RECORD = {"name": "crm", "city": "crm", "balance": "mainframe", "status": "mainframe", "tier": "legacy_crm"}
records = {"crm": {"name": "Ravi Kumar", "city": "Mumbai"}, "mainframe": {"name": "RAVI KUMAR", "balance": 7999.0, "status": "active", "city": "Pune"},
           "legacy_crm": {"tier": "gold", "city": "Mumbai"}}
merged, conflicts = {}, []
for field, owner in SYSTEM_OF_RECORD.items():
    values = {src: r[field] for src, r in records.items() if field in r}
    merged[field] = values.get(owner)
    distinct = {str(v).lower() for v in values.values()}
    if len(distinct) > 1: conflicts.append((field, values, owner))
print("merged:", merged)
for f, v, o in conflicts: print(f"conflict on {f}: {v} -> using {o}")
print("\nName differs only in case (fine). City differs for real: Pune in the mainframe. Someone should look.")
