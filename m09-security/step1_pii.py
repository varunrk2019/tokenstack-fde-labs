"""Step 1. Find and mask personal data before it reaches the model, then put it back in the reply.
Measured on 20 labelled strings, including ones the rules miss on purpose."""
import json, os
from guard import find_pii, mask, unmask

cases = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pii_cases.json")))
tp = fp = fn = 0
for c in cases:
    got = [k for _, _, k, _ in find_pii(c["text"])]
    exp = list(c["expect"])
    t = sum(min(got.count(k), exp.count(k)) for k in set(got + exp))
    tp += t; fp += len(got) - t; fn += len(exp) - t
    if got != exp:
        print(f"   MISMATCH  {c['text']!r}\n             found {got}, expected {exp}")
prec, rec = tp / (tp + fp), tp / (tp + fn)
print(f"\nfound right {tp}, false alarms {fp}, missed {fn}")
print(f"precision = {tp}/({tp}+{fp}) = {prec:.2f}   recall = {tp}/({tp}+{fn}) = {rec:.2f}")
print("The false alarm is a Bengaluru landline (080...) that looks like a mobile number. The misses are a UPI id and a")
print("bank account number, which these rules don't cover. Rules always have gaps;")
print("add patterns for the customer's own data, or use a trained detector (for example Microsoft Presidio) beside the rules.\n")

msg = "Hi, I'm Asha. Card 4111 1111 1111 1111 was charged twice for ORD-2024, call me on 9876543210."
masked, mp = mask(msg)
print("What the model sees :", masked)
reply = "Sorry about that. I've flagged the duplicate charge on <CARD_1> and we'll call <PHONE_1> within a day."
print("Model reply         :", reply)
print("What the customer sees:", unmask(reply, mp))
print("\nThe model never saw the card or phone number, so they can't end up in its logs, its provider's logs, or another reply.")
