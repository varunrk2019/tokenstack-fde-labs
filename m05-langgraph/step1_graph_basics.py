"""Step 1. A graph with no model at all: state, nodes, edges, a conditional edge and a reducer."""
import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    text: str
    route: str
    steps: Annotated[list, operator.add]     # every node adds to this list; without the reducer it would be replaced


def classify(s):
    t = s["text"].lower()
    route = "billing" if any(w in t for w in ["refund", "charged", "invoice"]) else "tech" if any(w in t for w in ["error", "crash", "login"]) else "other"
    return {"route": route, "steps": [f"classify -> {route}"]}


def billing(s): return {"steps": ["billing team handles it"]}
def tech(s): return {"steps": ["tech team handles it"]}
def other(s): return {"steps": ["general queue"]}


g = StateGraph(State)
g.add_node("classify", classify); g.add_node("billing", billing); g.add_node("tech", tech); g.add_node("other", other)
g.add_edge(START, "classify")
g.add_conditional_edges("classify", lambda s: s["route"], ["billing", "tech", "other"])
for n in ["billing", "tech", "other"]:
    g.add_edge(n, END)
app = g.compile()

print("The graph as Mermaid text (paste into mermaid.live to see it):\n")
print(app.get_graph().draw_mermaid())
for text in ["I was charged twice", "The app crashes at login", "Do you ship to Pune?"]:
    out = app.invoke({"text": text, "steps": []})
    print(f"{text!r:32} -> steps {out['steps']}")
print("\nA graph is just functions (nodes) that each return a PART of the state, and edges that say what runs next.")
