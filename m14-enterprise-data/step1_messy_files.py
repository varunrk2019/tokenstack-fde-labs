"""Step 1. A real export from an old billing system: mixed date formats, Indian number grouping, rupee signs,
blank and negative amounts, an impossible date. Clean what you can, quarantine the rest, and report both."""
import csv, os
from messy import parse_amount, parse_date, norm_name

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "billing_export.csv")
clean, quarantine = [], []
for r in csv.DictReader(open(path, encoding="utf-8")):
    amt = parse_amount(r["amount"]); d, note = parse_date(r["inv_date"]); cur = r["currency"].strip().upper()
    problems = []
    if amt is None: problems.append("missing or unreadable amount")
    elif amt < 0: problems.append("negative amount (credit note?)")
    if d is None: problems.append(note)
    if cur != "INR": problems.append(f"currency {cur}: needs a rate and a date to convert")
    row = {"invoice": r["invoice_no"], "customer": norm_name(r["customer"]), "date": str(d) if d else None, "amount": amt}
    (quarantine if problems else clean).append((row, problems))
print(f"{len(clean)} clean rows, {len(quarantine)} quarantined\n")
for row, _ in clean: print("  ok   ", row)
for row, p in quarantine: print("  HOLD ", row["invoice"], "->", "; ".join(p))
print("""
'1,23,456.00' is one lakh twenty-three thousand: 123456.0. '03/11/2026' is 3 November here (day first, the Indian
convention); a US export would mean 11 March. Ask the customer which, in writing, before you load a single row.
INV-003 reads as 11 December, a month after every other invoice: maybe it was written US-style (12 November).
Dates that stand out from the rest are worth a question too.
Quarantine is a feature: send the list back to the data owner instead of guessing.""")
