"""Step 1. The baseline: a tool-using support agent in plain Python with the OpenAI client (as in lab 1).
Count the lines: everything a framework does for you is in here, visible."""
import json, os
from common.llm import client, MODEL
from shop import get_order, refund_policy

TOOLS = [
    {"type": "function", "function": {"name": "get_order", "description": "Look up an order by id like ORD-1004.",
                                      "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}}},
    {"type": "function", "function": {"name": "refund_policy", "description": "Read a policy section: returns, damaged, late or approval.",
                                      "parameters": {"type": "object", "properties": {"topic": {"type": "string", "enum": ["returns", "damaged", "late", "approval"]}}, "required": ["topic"]}}},
]
FUNCS = {"get_order": get_order, "refund_policy": refund_policy}


def run(question, max_turns=6):
    msgs = [{"role": "system", "content": "You are ShopKart support. Use tools for facts. Be brief."}, {"role": "user", "content": question}]
    for turn in range(max_turns):
        m = client.chat.completions.create(model=MODEL, messages=msgs, tools=TOOLS, temperature=0).choices[0].message
        if not m.tool_calls:
            return m.content, turn + 1
        msgs.append({"role": "assistant", "content": m.content, "tool_calls": [tc.model_dump() for tc in m.tool_calls]})
        for tc in m.tool_calls:
            out = FUNCS[tc.function.name](**json.loads(tc.function.arguments))
            print(f"   tool {tc.function.name}({tc.function.arguments}) -> {out[:70]}")
            msgs.append({"role": "tool", "tool_call_id": tc.id, "content": out})
    return "Sorry, I couldn't finish that.", max_turns


if __name__ == "__main__":
    ans, turns = run("My order ORD-1004 is late. What do I get?")
    print(f"answer after {turns} model calls: {ans}\n")
    n = sum(1 for l in open(os.path.abspath(__file__)) if l.strip() and not l.strip().startswith(("#", '"""')))
    print(f"This file: about {n} lines of code. You own the loop, the schemas, retries, tracing and state.")
