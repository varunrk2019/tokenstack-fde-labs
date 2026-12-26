"""The same job done as a free-roaming agent: the model picks tools and decides the route itself.

Run it, then compare with qualify.py. Count how often its answers change between runs,
and whether you could explain each decision to a sales manager. That comparison is the lesson.

    uv run python -m project.agent_mode --runs 3
"""
import argparse, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.llm import chat, usage_line
from tools import company_lookup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPS = json.load(open(os.path.join(ROOT, "data", "reps.json")))
CRM_TEXT = open(os.path.join(ROOT, "data", "crm_accounts.csv")).read()
SCHEMA = [{"type": "function", "function": {"name": "company_lookup", "description": "Company size, country, revenue",
           "parameters": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}}}]
SYSTEM = f"""You qualify sales leads. Decide if the lead is qualified and where to route it.
Routes: one of {list(REPS.values())}, or "nurture", "support", "drop".
Existing CRM accounts:\n{CRM_TEXT}
Use company_lookup if you need company size. Finish with JSON only: {{"qualified": "yes"|"no", "route": "..."}}"""


def run_one(lead, temperature):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": json.dumps(lead)}]
    for _ in range(4):
        m = chat(msgs, tools=SCHEMA, temperature=temperature)
        if not m.tool_calls:
            try:
                txt = m.content.strip().strip("`").removeprefix("json").strip()
                return json.loads(txt[txt.index("{"): txt.rindex("}") + 1])
            except Exception:
                return {"qualified": "?", "route": f"unparseable: {m.content[:60]!r}"}
        msgs.append({"role": "assistant", "content": m.content or "", "tool_calls": [t.model_dump() for t in m.tool_calls]})
        for t in m.tool_calls:
            msgs.append({"role": "tool", "tool_call_id": t.id, "content": company_lookup(**json.loads(t.function.arguments))})
    return {"qualified": "?", "route": "step limit"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--runs", type=int, default=3); ap.add_argument("--temperature", type=float, default=0.7)
    a = ap.parse_args()
    changed = 0
    leads = list(csv.DictReader(open(os.path.join(ROOT, "data", "leads.csv"))))
    for lead in leads:
        res = [run_one(lead, a.temperature) for _ in range(a.runs)]
        routes = [r.get("route") for r in res]
        same = len(set(routes)) == 1
        changed += 0 if same else 1
        print(f"{lead['id']}  {'stable ' if same else 'CHANGED'}  {routes}")
    print(f"\n{changed}/{len(leads)} leads got different routes across {a.runs} runs.", usage_line())
