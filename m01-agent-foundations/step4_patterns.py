"""Step 4: the four agent patterns, one small demo each.

    uv run python step4_patterns.py routing
    uv run python step4_patterns.py reflection
    uv run python step4_patterns.py planning
(tool use was step 3)
"""
import json, sys
from common.llm import ask, ask_json, usage_line
from tools import TOOLS

# ---------------------------------------------------------------- ROUTING
TICKETS = [
    "I was charged twice for my December invoice.",
    "The export button gives a blank file since yesterday.",
    "Can I get a quote for 50 more seats?",
    "Your product is great, just saying thanks!",
]
ROUTES = ["billing", "technical", "sales", "other"]


def keyword_route(t):
    """Rules first. Cheap, instant, predictable. Use the model only when rules can't decide."""
    t = t.lower()
    if any(w in t for w in ["charged", "invoice", "refund"]): return "billing"
    if any(w in t for w in ["error", "blank", "crash", "bug"]): return "technical"
    if any(w in t for w in ["quote", "price", "seats"]): return "sales"
    return None


def llm_route(t):
    out = ask_json(f'Classify this support ticket. Reply as JSON {{"route": one of {ROUTES}}}.\nTicket: {t}')
    r = (out or {}).get("route")
    return r if r in ROUTES else "human"   # never trust the label blindly: validate, fall back


def routing():
    for t in TICKETS:
        k = keyword_route(t)
        r = k or llm_route(t)
        print(f"{'rules' if k else 'model'} -> {r:9s} | {t}")

# ---------------------------------------------------------------- REFLECTION


def check(email, company):
    """Deterministic checks first. A critic model is only needed for what code can't check."""
    problems = []
    words = len(email.split())
    if words > 120: problems.append(f"too long: {words} words, limit 120")
    if company.lower() not in email.lower(): problems.append(f"does not mention {company}")
    if email.count("?") > 2: problems.append("too many questions; ask for one thing")
    return problems


def reflection():
    company = "Northwind Logistics"
    task = (f"Write a short cold email to the VP Operations at {company}, a logistics firm with 4 warehouses "
            "whose invoice matching is manual. Offer a 20-minute call.")
    draft = ask(task)
    for rnd in range(1, 4):
        problems = check(draft, company)
        critique = ask(f"Critique this sales email in 3 bullet points: is it specific, polite, and does it make one clear ask?\n\n{draft}")
        print(f"\n=== round {rnd}: {len(draft.split())} words, rule problems: {problems or 'none'} ===\n{draft}\n--- critic ---\n{critique}")
        if not problems:
            break
        draft = ask(f"Rewrite the email to fix these problems: {problems}. Also consider: {critique}\n\nEmail:\n{draft}\n\nReply with the email only.")
    print("\nFINAL:\n" + draft)

# ---------------------------------------------------------------- PLANNING


def planning():
    goal = "Compare revenue per employee (in lakh rupees) of Acme Robotics and Granite Insurance and say which is higher."
    plan = ask_json(
        "Make a plan as JSON: {\"steps\": [{\"tool\": \"company_lookup\" or \"calculator\", \"input\": \"...\"}]}. "
        "Only plan lookups; we'll do the maths after.\nGoal: " + goal) or {"steps": []}
    print("PLAN:", json.dumps(plan, indent=1))
    facts = []
    for s in plan.get("steps", [])[:6]:          # cap the plan length too
        tool, arg = s.get("tool"), s.get("input", "")
        if tool == "company_lookup":
            out = TOOLS[tool](arg)
            facts.append(out)
            print(f"EXECUTE {tool}({arg!r}) -> {out}")
    # The arithmetic is done by code, not by the model: models are bad at long division.
    rows = []
    for f in facts:
        try:
            d = json.loads(f)
            rows.append((d["company"], d["revenue_cr"] * 100 / d["employees"]))
        except Exception:
            pass
    for name, v in rows:
        print(f"  {name}: revenue per employee = {v:.2f} lakh")
    print("ANSWER:", ask(f"Goal: {goal}\nComputed facts: {rows}\nAnswer in one sentence."))


if __name__ == "__main__":
    {"routing": routing, "reflection": reflection, "planning": planning}[sys.argv[1] if len(sys.argv) > 1 else "routing"]()
    print(usage_line())
