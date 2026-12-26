"""Makes the lab's ticket data (fixed seed, so everyone gets the same files).
english.jsonl: 600 tickets, the 'general' data a base model learned from.
hinglish_train.jsonl / hinglish_test.jsonl: a new customer whose users write Hindi-English mix. Only 60 labelled for training, using 4 of the 6 phrasings per label; the test set uses all 6, so 2 are new."""
import json, os, random
R = random.Random(7)
LABELS = ["late", "damaged", "refund", "payment", "account"]
EN = {
    "late": ["my order has not arrived", "parcel is late", "delivery is delayed again", "still waiting for my package", "where is my order, it is overdue", "courier has not come"],
    "damaged": ["the item arrived broken", "screen is cracked", "box was crushed and product damaged", "received a damaged product", "the glass is shattered", "it came torn"],
    "refund": ["I want my money back", "please refund my order", "when will I get the refund", "refund not received yet", "cancel and refund", "return and refund please"],
    "payment": ["money deducted but order failed", "charged twice", "payment failed at checkout", "card was debited two times", "UPI payment pending", "amount debited but no confirmation"],
    "account": ["cannot log in", "forgot my password", "OTP not coming", "account is locked", "want to change my email", "my account got blocked"],
}
HI = {
    "late": ["parcel abhi tak nahi aaya", "order kab aayega", "delivery bahut late hai", "courier wala nahi aaya", "mera saman abhi tak nahi pahuncha", "kitne din aur lagenge"],
    "damaged": ["saman tuta hua aaya", "screen toot gayi hai", "dabba phata hua tha", "product kharab nikla", "glass toota hua mila", "item damage hokar aaya"],
    "refund": ["paise wapas chahiye", "refund kab milega", "mera refund abhi tak nahi aaya", "order cancel karke paise lautao", "return karke paisa wapas do", "refund jaldi karo"],
    "payment": ["paise kat gaye par order nahi hua", "do baar paise kate", "payment fail ho gaya", "card se do baar charge hua", "UPI se paisa gaya par confirm nahi", "amount kat gaya order nahi dikha"],
    "account": ["login nahi ho raha", "password bhool gaya", "OTP nahi aa raha", "account lock ho gaya", "email badalna hai", "account block kar diya"],
}
PRE_EN = ["", "hi, ", "hello, ", "urgent: ", "please help, "]
POST_EN = ["", " please help", " this is the second time", " order ORD-{n}", " very bad service"]
PRE_HI = ["", "bhai ", "sir ", "jaldi dekho ", "hello ji "]
POST_HI = ["", " please", " dusri baar ho raha hai", " order ORD-{n}", " bahut bura service"]


def make(src, pre, post, n, customers, phrases=None):
    rows = []
    for i in range(n):
        lab = LABELS[i % 5]
        t = R.choice(pre) + R.choice(src[lab][:phrases] if phrases else src[lab]) + R.choice(post).format(n=R.randint(1000, 9999))
        rows.append({"text": t, "label": lab, "customer": f"C-{R.randint(1, customers):03d}"})
    R.shuffle(rows)
    return rows


here = os.path.dirname(os.path.abspath(__file__))
for name, rows in [("english.jsonl", make(EN, PRE_EN, POST_EN, 600, 200)),
                   ("hinglish_train.jsonl", make(HI, PRE_HI, POST_HI, 60, 20, phrases=4)),
                   ("hinglish_test.jsonl", make(HI, PRE_HI, POST_HI, 200, 60)),
                   ("english_test.jsonl", make(EN, PRE_EN, POST_EN, 200, 60)),
                   ("hinglish_unlabelled.jsonl", make(HI, PRE_HI, POST_HI, 300, 80))]:
    with open(os.path.join(here, name), "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
print("written")
