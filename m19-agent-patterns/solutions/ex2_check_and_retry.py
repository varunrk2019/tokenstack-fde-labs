"""Exercise 2 solution: after the research agent answers, check coverage in code: every vendor in the question should
have a fact about every attribute asked. If something is missing, search once more for it, then say what's still unknown."""
import _path  # noqa: F401
import json, re
import tools
question = {"vendors": ["Vendor A", "Vendor B"], "attributes": {"price": "per GB-month", "region": "region"}}
answer = ["Vendor B offers an India region in Mumbai [D4]", "Vendor B charges $0.08 per GB-month [D3]", "Vendor A charges $0.10 per GB-month [D1]"]
gaps = [(v, a) for v in question["vendors"] for a, k in question["attributes"].items() if not any(v in s and k in s for s in answer)]
print("gaps after the first answer:", gaps)
for v, a in gaps:
    hits = json.loads(tools.search_docs(f"{v} {a} security"))
    for h in hits:
        d = json.loads(tools.read_doc(h["id"]))
        if v in d["text"] and "region" in d["text"]:
            answer.append(f"{d['text'].split('. ')[0]} [{d['id']}]"); break
    else:
        answer.append(f"Not found: {v} {a}.")
print("\n".join(answer))
