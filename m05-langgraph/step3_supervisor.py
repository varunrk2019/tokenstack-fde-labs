"""Step 3. Multi-agent: a supervisor model picks which worker runs next. Code checks every choice."""
import json, operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from common.llm import ask_json, ask
import support

WORKERS = ["orders", "policy", "writer"]
MAX_TURNS = 6


class S(TypedDict):
    ticket: str
    work: str                                   # shared notes every worker can read
    turns: int
    trace: Annotated[list, operator.add]


SUP = """You are the supervisor of a support team. Workers: orders (looks up the order), policy (reads the refund policy),
writer (writes the reply). Pick the ONE worker that should act next, or FINISH when a reply exists.
Reply with JSON only: {"next": "orders | policy | writer | FINISH", "why": "short reason"}
Ticket: {ticket}
Work so far:
{work}"""


def supervisor(s):
    d = ask_json(SUP.replace("{ticket}", s["ticket"]).replace("{work}", s["work"] or "(nothing yet)")) or {}
    nxt = d.get("next")
    if nxt not in WORKERS + ["FINISH"]:                # never trust the model's choice blindly
        nxt = "FINISH" if "REPLY:" in s["work"] else "writer"
    if s["turns"] >= MAX_TURNS:                        # hard stop, whatever the model says
        nxt = "FINISH"
    return {"turns": s["turns"] + 1, "trace": [f"supervisor -> {nxt} ({d.get('why', 'fallback')})"], "work": s["work"] + f"\n#next={nxt}"}


def route(s):
    nxt = s["work"].rsplit("#next=", 1)[-1].strip()
    return END if nxt == "FINISH" else nxt


def orders(s):
    import re
    m = re.search(r"ORD-\d+", s["ticket"])
    o = support.get_order(m.group(0) if m else None)
    return {"work": s["work"] + f"\nORDER: {json.dumps(o)}", "trace": ["orders worker"]}


def policy(s):
    topic = "damaged" if "crack" in s["ticket"] or "broken" in s["ticket"] else "returns"
    return {"work": s["work"] + f"\nPOLICY: {support.policy_section(topic)}", "trace": ["policy worker"]}


def writer(s):
    import re
    m = re.search(r"ORD-\d+", s["ticket"])
    issue = "damaged" if "crack" in s["ticket"] or "broken" in s["ticket"] else "return"
    d = support.decide(support.get_order(m.group(0) if m else None), issue)     # code decides, the model only writes
    text = ask(f"Write the reply to the customer in two sentences. Decision: {d['action']} of Rs {d['amount']} because {d['reason']}"
               + (", pending approval by a support lead." if d["needs_approval"] else ".") + "\nNotes:\n" + s["work"])
    return {"work": s["work"] + f"\nREPLY: {text}", "trace": ["writer worker"]}


g = StateGraph(S)
g.add_node("supervisor", supervisor)
for name, fn in [("orders", orders), ("policy", policy), ("writer", writer)]:
    g.add_node(name, fn)
    g.add_edge(name, "supervisor")             # every worker reports back to the supervisor
g.add_edge(START, "supervisor")
g.add_conditional_edges("supervisor", route, WORKERS + [END])
app = g.compile()

out = app.invoke({"ticket": "The smartphone in ORD-1002 arrived with a cracked screen!", "work": "", "turns": 0, "trace": []})
for t in out["trace"]:
    print(" ", t)
print("\nReply:", out["work"].split("REPLY:", 1)[-1].split("\n#next")[0].strip()[:200])
print(f"\nSupervisor turns: {out['turns']} (limit {MAX_TURNS}). Each turn is one extra model call: here",
      f"{out['turns']} supervisor calls + 1 writer call, against 2 calls for the fixed graph in step 4.")
print("Use a supervisor when the order of work really varies. When it doesn't, a fixed graph is cheaper and easier to test.")
