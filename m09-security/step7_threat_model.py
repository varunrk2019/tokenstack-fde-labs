"""Step 7. Put it together as a threat model, the document a customer's security team expects before go-live."""
import os
print(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "threat_model.md")).read())
print("Copy data/threat_model.md, add a row for each asset in your own project, and name an owner for every mitigation.")
