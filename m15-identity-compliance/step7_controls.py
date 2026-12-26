"""Step 7. Map what auditors and regulators ask for to where it lives in the system, with the evidence you'd hand over.
FDEs rarely own compliance, but you'll be asked these questions in the customer's security review."""
import os
print(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "controls.md")).read())
print("This table is a starting point for a conversation with the customer's compliance team, not legal advice.")
