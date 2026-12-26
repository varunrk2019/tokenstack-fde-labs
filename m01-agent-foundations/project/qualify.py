"""CRM Lead Qualifier.

Design rule: code does everything code can do (dedupe, enrichment, segment, scoring, routing).
The model does the ONE fuzzy job code can't: read the free-text message and judge intent.
Every decision is written with a reason trail, so a sales manager can audit it.

    uv run python -m project.qualify          # writes project/decisions.jsonl
    uv run python -m project.eval             # scores it against data/labels.csv
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.llm import ask_json, usage_line

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)
COMPANIES = json.load(open(D("companies.json")))
REPS = json.load(open(D("reps.json")))
CRM = {r["company"]: r for r in csv.DictReader(open(D("crm_accounts.csv")))}
FREE_MAIL = {"freemail.example", "gmail.com", "yahoo.com", "outlook.com", "hotmail.com"}
THRESHOLD = 60

INTENT_PROMPT = """Read this inbound sales lead message and classify it.
Reply with JSON only:
{{"intent": "buying" | "researching" | "support" | "spam",
  "urgency": "high" | "medium" | "low",
  "budget_mentioned": true | false,
  "reason": "<one short sentence>"}}
buying = wants a demo, pricing, pilot, or to purchase/replace a vendor.
researching = curious, no timeline. support = an existing user with a problem. spam = junk.
urgency high = within a month or a named near deadline; medium = within a quarter; low = none.
Message: {msg}"""


def segment(emp):
    return "smb" if emp < 200 else ("mid" if emp <= 2000 else "enterprise")


def seniority_points(title):
    t = title.lower()
    if any(w in t for w in ["chief", "vp", "head", "director", "founder", "cfo", "cto", "ceo"]): return 20
    if "manager" in t: return 10
    return 0


def extract_intent(msg):
    out = ask_json(INTENT_PROMPT.format(msg=msg))
    ok = (isinstance(out, dict) and out.get("intent") in {"buying", "researching", "support", "spam"}
          and out.get("urgency") in {"high", "medium", "low"})
    if not ok:                        # schema check: if the model's output is unusable, say so
        return {"intent": "unknown", "urgency": "low", "budget_mentioned": False, "reason": f"bad model output: {out}"}
    out["budget_mentioned"] = bool(out.get("budget_mentioned"))
    return out


def qualify(lead, seen):
    trail = []
    key = (lead["name"].lower(), lead["company"].lower())
    if key in seen:
        return dict(id=lead["id"], qualified="no", route="duplicate", score=0, trail=[f"same person as {seen[key]}"])
    seen[key] = lead["id"]

    co = COMPANIES.get(lead["company"])
    seg = segment(co["employees"]) if co else "smb"
    region = "India" if co and co["country"] == "India" else "International"
    trail.append(f"enrichment: {co['employees'] if co else 'unknown'} employees -> {seg}, region {region}")

    intent = extract_intent(lead["message"])
    trail.append(f"model: intent={intent['intent']}, urgency={intent['urgency']}, budget={intent['budget_mentioned']} ({intent['reason']})")
    if intent["intent"] == "spam":
        return dict(id=lead["id"], qualified="no", route="drop", score=0, trail=trail)
    if intent["intent"] == "support":
        return dict(id=lead["id"], qualified="no", route="support", score=0, trail=trail)
    if intent["intent"] == "unknown":
        return dict(id=lead["id"], qualified="no", route="needs_human", score=0, trail=trail)

    score = {"buying": 40, "researching": 10}[intent["intent"]]
    score += {"high": 20, "medium": 10, "low": 0}[intent["urgency"]]
    score += 15 if intent["budget_mentioned"] else 0
    score += seniority_points(lead["title"])
    score += {"enterprise": 10, "mid": 10, "smb": 0}[seg]
    if lead["email"].split("@")[1].lower() in FREE_MAIL:
        score -= 10
        trail.append("free email domain: -10")
    trail.append(f"score {score} (threshold {THRESHOLD})")

    if score < THRESHOLD:
        return dict(id=lead["id"], qualified="no", route="nurture", score=score, trail=trail)
    acct = CRM.get(lead["company"])
    if acct and acct["status"] == "open opportunity":
        trail.append(f"existing open opportunity -> keep with {acct['owner']}")
        return dict(id=lead["id"], qualified="yes", route=acct["owner"], score=score, trail=trail)
    return dict(id=lead["id"], qualified="yes", route=REPS[f"{region}|{seg}"], score=score, trail=trail)


if __name__ == "__main__":
    seen, out = {}, []
    for lead in csv.DictReader(open(D("leads.csv"))):
        d = qualify(lead, seen)
        out.append(d)
        print(f"{d['id']}  {d['qualified']:3s}  score {d['score']:>3}  -> {d['route']}")
        for t in d["trail"]:
            print(f"        {t}")
    with open(os.path.join(ROOT, "project", "decisions.jsonl"), "w") as f:
        for d in out:
            f.write(json.dumps(d) + "\n")
    print("\nwrote project/decisions.jsonl", usage_line())
