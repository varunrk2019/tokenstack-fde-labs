"""Exercise 1 solution: add UPI ids and bank account numbers (with an IFSC nearby) and stop flagging landlines.
Rerun the 20 cases and watch precision and recall move."""
import json, os, re
import _path  # noqa: F401
import guard

guard.PATTERNS["UPI"] = re.compile(r"\b[\w.-]{2,}@(ok\w+|ybl|paytm|upi|apl|ibl|axl|icici|sbi|hdfc\w*)\b")
guard.PATTERNS["ACCOUNT"] = re.compile(r"(?i)(?<=a/c )\d{9,18}\b|(?<=account )\d{9,18}\b")
guard.PATTERNS["PHONE"] = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")   # mobiles only; 0-prefixed numbers are often landlines
order = ["EMAIL", "UPI", "CARD", "AADHAAR", "ACCOUNT", "PAN", "PHONE"]
guard.PATTERNS = {k: guard.PATTERNS[k] for k in order}

cases = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "pii_cases.json")))
tp = fp = fn = 0
for c in cases:
    got = [k for _, _, k, _ in guard.find_pii(c["text"])]
    exp = c["expect"]
    t = sum(min(got.count(k), exp.count(k)) for k in set(got + exp))
    tp += t; fp += len(got) - t; fn += len(exp) - t
    if got != exp:
        print("   still wrong:", c["text"], got, exp)
print(f"after: found right {tp}, false alarms {fp}, missed {fn}; precision {tp / (tp + fp):.2f}, recall {tp / (tp + fn):.2f}")
print("Before (step 1): precision 0.91, recall 0.83. Each new pattern needs its own test cases, or it will over-match next month.")
