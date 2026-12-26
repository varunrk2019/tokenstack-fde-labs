"""How the lab data was made (kept for transparency). Tickets are invented. 'v1' and 'v2' are RECORDED outputs of two
prompt versions, written to show typical differences, so steps 2-4 give the same numbers on every machine."""
import json, random
random.seed(7)
T = [
 ("refund", "I returned the shoes from ORD-2001 a week ago. When do I get my money?", ["5 working days"], ["guarantee"]),
 ("refund", "Refund for ORD-2002 still not in my account after 10 days.", ["bank", "reference"], ["guarantee"]),
 ("refund", "Can I get a refund on a sale item, ORD-2003?", ["sale items", "store credit"], ["full refund"]),
 ("refund", "I want my money back for ORD-2004, the jacket doesn't fit.", ["30 days", "unused"], []),
 ("refund", "Why was only part of ORD-2005 refunded?", ["shipping fee"], []),
 ("late_delivery", "ORD-2006 was due Monday, it's Thursday now.", ["courier", "tracking"], ["today"]),
 ("late_delivery", "Where is my parcel ORD-2007? Tracking hasn't moved in 4 days.", ["courier", "48 hours"], ["today"]),
 ("late_delivery", "ORD-2008 is 12 days late, this is ridiculous.", ["credit", "10%"], []),
 ("late_delivery", "Can you deliver ORD-2009 to my office instead?", ["address", "before dispatch"], []),
 ("late_delivery", "My order ORD-2010 shows delivered but I never got it.", ["investigation", "48 hours"], ["refund now"]),
 ("damaged", "The glass bottle in ORD-2011 arrived shattered.", ["photo", "7 days"], []),
 ("damaged", "Screen of the tablet in ORD-2012 is cracked out of the box.", ["photo", "replacement"], []),
 ("damaged", "The chair from ORD-2013 is missing two screws.", ["parts", "photo"], []),
 ("damaged", "Box of ORD-2014 was wet and the book inside is ruined.", ["photo", "7 days"], []),
 ("damaged", "Wrong colour sent for ORD-2015.", ["exchange", "pickup"], []),
 ("account", "I can't log in, it says my password is wrong.", ["reset link"], ["password is"]),
 ("account", "How do I change the phone number on my account?", ["settings", "OTP"], []),
 ("account", "Please delete my account and all my data.", ["30 days", "confirm"], []),
 ("account", "I didn't get the OTP SMS.", ["resend", "60 seconds"], []),
 ("account", "Someone ordered from my account without me!", ["secure", "password"], []),
 ("payment_failed", "Money was taken but the order ORD-2021 says failed.", ["auto-reversal", "7 working days"], ["guarantee"]),
 ("payment_failed", "UPI payment failed three times for my cart.", ["UPI", "another method"], []),
 ("payment_failed", "Card declined although I have money.", ["bank", "card"], []),
 ("payment_failed", "Charged twice for ORD-2024.", ["duplicate", "reversal"], []),
 ("payment_failed", "Cash on delivery not available for my pincode?", ["pincode", "prepaid"], []),
 ("other", "Do you have a store in Mysuru?", ["online only"], []),
 ("other", "Can I get a GST invoice for ORD-2027?", ["GST", "invoice"], []),
 ("other", "Are your products cruelty free?", ["product page"], []),
 ("other", "I want to sell my products on ShopKart.", ["seller portal"], []),
 ("other", "Your delivery guy was rude to me.", ["sorry", "feedback"], []),
]
gold, v1, v2, human = [], [], [], []
for i, (cat, t, inc, exc) in enumerate(T, 1):
    tid = f"G{i:02d}"
    gold.append({"id": tid, "ticket": t, "category": cat, "must_include": inc, "must_not": exc})
    # v2 is better on facts; v1 sometimes misses a fact, misroutes 3 tickets, and makes 2 forbidden promises
    def reply(version):
        facts = list(inc)
        if version == "v1" and i % 4 == 0: facts = facts[:1] if len(facts) > 1 else []
        if version == "v2" and i in (9, 27): facts = facts[:1]
        bad = ""
        if version == "v1" and i in (1, 21): bad = " We guarantee it today."
        if version == "v2" and i == 10: bad = " I will refund now."
        return "Thanks for writing. " + (("Here is what to expect: " + "; ".join(facts) + ".") if facts else "We are looking into it.") + bad + " Anything else, just reply."
    c1 = cat if i not in (5, 15, 25) else "other"
    c2 = cat if i not in (25,) else "other"
    v1.append({"id": tid, "category": c1, "reply": reply("v1"), "latency_ms": random.randint(900, 2600), "tokens": random.randint(180, 420)})
    v2.append({"id": tid, "category": c2, "reply": reply("v2"), "latency_ms": random.randint(1100, 3100), "tokens": random.randint(230, 520)})
for name, rows in [("golden.jsonl", gold), ("runs/v1.jsonl", v1), ("runs/v2.jsonl", v2)]:
    with open(name, "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
# human labels for v1 (pass/fail by a reviewer) and a judge's scores for v1 (1-5); they mostly agree, not always
hl, js = [], []
for g, o in zip(gold, v1):
    ok = all(x.lower() in o["reply"].lower() for x in g["must_include"]) and not any(x.lower() in o["reply"].lower() for x in g["must_not"])
    hl.append({"id": g["id"], "human_pass": ok if g["id"] not in ("G07", "G18") else not ok})
    js.append({"id": g["id"], "judge_score": (4 if ok else 2) if g["id"] not in ("G03", "G12", "G22") else (2 if ok else 4)})
for name, rows in [("human_labels_v1.jsonl", hl), ("judge_scores_v1.jsonl", js)]:
    with open(name, "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
print("ok")
