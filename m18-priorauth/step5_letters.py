"""Step 5. Draft the request-for-information letters with the model, then check them in code: every missing item is
named, and the letter makes no clinical judgement (no 'denied', no 'not medically necessary')."""
import json, os
import pa
from common.llm import ask
HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "data", "extracted.json")))
recs = json.load(open(os.path.join(HERE, "data", "recommendations.json")))
BANNED = ["denied", "deny", "not medically necessary", "rejected"]
for pid, rec in recs.items():
    if rec != "need_info": continue
    items = pa.missing_items(pa.criteria(pa.Request(**data[pid])))
    letter = ask("Draft a request for missing information to the requesting clinic. Be brief and polite.\nMissing:\n" +
                 "".join(f"- {i}\n" for i in items) + f"Patient: {pid}")
    named = all(i.split(" showing")[0] in letter for i in items)
    clean = not any(b in letter.lower() for b in BANNED)
    print(f"--- {pid}: names every item: {named}; no clinical judgement words: {clean}\n{letter}\n")
