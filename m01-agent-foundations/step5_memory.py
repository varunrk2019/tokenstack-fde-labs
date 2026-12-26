"""Step 5: memory. Short-term = the messages you resend. Long-term = facts you store and search.

Long-term memory here is a tiny vector store: a list of (text, vector) saved to a JSON file.
Module 2 and 3 swap this for a real vector database.
"""
import json, math, os, sys
from common.llm import ask, embed, usage_line

STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory_store.json")


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def load():
    return json.load(open(STORE)) if os.path.exists(STORE) else []


def remember(facts):
    items = load()
    for f, v in zip(facts, embed(facts)):
        items.append({"text": f, "vec": v})
    json.dump(items, open(STORE, "w"))
    print(f"stored {len(facts)} facts (total {len(items)}), vector length {len(items[-1]['vec'])}")


def recall(query, k=2):
    q = embed([query])[0]
    scored = sorted(((cosine(q, it["vec"]), it["text"]) for it in load()), reverse=True)
    for s, t in scored:
        print(f"  {s:.3f}  {t}")
    return [t for s, t in scored[:k]]


def trim(messages, max_chars=600):
    """Short-term memory budget: keep the system message, drop the oldest turns until it fits."""
    sys_msg, rest = messages[0], messages[1:]
    while rest and sum(len(m["content"]) for m in rest) > max_chars:
        rest.pop(0)
    return [sys_msg] + rest


if __name__ == "__main__":
    if os.path.exists(STORE):
        os.remove(STORE)
    remember([
        "Asha at Northwind Logistics prefers calls on Tuesday mornings.",
        "Northwind's budget for invoice automation is approved for this quarter.",
        "Acme Robotics renews its current vendor contract in March.",
        "Granite Insurance requires a security review before any pilot.",
        "Bluefin Health is comparing two vendors and decides in six weeks.",
    ])
    q = sys.argv[1] if len(sys.argv) > 1 else "When should I call the Northwind contact?"
    print(f"\nQUERY: {q}\nsimilarity scores:")
    top = recall(q)
    print("\nANSWER:", ask(f"Use only these notes to answer.\nNotes: {top}\nQuestion: {q}"))

    print("\nShort-term trimming demo:")
    msgs = [{"role": "system", "content": "be brief"}] + [{"role": "user", "content": f"message {i} " + "x" * 150} for i in range(8)]
    print(f"  before: {len(msgs)} messages, after trim: {len(trim(msgs))} messages")
    print(usage_line())
