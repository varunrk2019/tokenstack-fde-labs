"""Step 5. The same customer in two systems with different spellings. Match billing names to CRM records, scored
against labelled pairs, and see why a single similarity threshold isn't enough."""
import csv, json, os
from difflib import SequenceMatcher
from messy import norm_name

HERE = os.path.dirname(os.path.abspath(__file__))
crm = json.load(open(os.path.join(HERE, "data", "crm.json")))
billing = sorted({norm_name(r["customer"]) for r in csv.DictReader(open(os.path.join(HERE, "data", "billing_export.csv")))})
TRUTH = {"Asha Rao": "CRM-1", "Ravi Kumar": "CRM-2", "R. Gupta": "CRM-3", "Fatima Khan": "CRM-5", "Priya Nair": "CRM-6"}


def sim(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


for th in (0.95, 0.85, 0.70):
    tp = fp = fn = 0; notes = []
    for name in billing:
        best = max(crm, key=lambda c: sim(name, c["name"])); s = sim(name, best["name"])
        pred = best["crm_id"] if s >= th else None; want = TRUTH.get(name)
        if pred and pred == want: tp += 1
        elif pred and pred != want: fp += 1; notes.append(f"{name} -> {best['name']} ({s:.2f}) WRONG")
        if want and pred != want: fn += 1
    print(f"threshold {th}: right {tp}, wrong {fp}, missed {fn}  {'; '.join(notes)}")
print(f"\nAt 0.70, 'R. Gupta' matched 'Rahul Gupta' ({sim('R. Gupta', 'Rahul Gupta'):.2f}), but 'Rahul Gupte' scores {sim('R. Gupta', 'Rahul Gupte'):.2f}: only {sim('R. Gupta', 'Rahul Gupta') - sim('R. Gupta', 'Rahul Gupte'):.2f} apart, so one typo could flip it.")
print(f"'Rahul Gupta' vs 'Rahul Gupte' scores {sim('Rahul Gupta', 'Rahul Gupte'):.2f}: two different people in the CRM.")
print("So use more than the name (city, phone, email, PAN where allowed), send borderline pairs to a person, and")
print("keep a table of confirmed matches so the same question isn't asked twice.")
