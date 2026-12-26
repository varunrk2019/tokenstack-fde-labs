"""Step 2. Agents get stuck. Give the loop hard limits and show each one firing, using a scripted 'model' so the
behaviour is exact: a model that keeps repeating one search, and one that never stops."""
import json
import agent, tools


class Call:                       # a minimal stand-in for an API tool call
    def __init__(self, i, name, args): self.id, self.function = f"c{i}", type("F", (), {"name": name, "arguments": json.dumps(args)})()
    def model_dump(self): return {"id": self.id, "type": "function", "function": {"name": self.function.name, "arguments": self.function.arguments}}


class Msg:
    def __init__(self, calls=None, content=None): self.tool_calls, self.content = calls, content


n = [0]
def repeater(msgs):
    n[0] += 1; return Msg([Call(n[0], "search_docs", {"query": "vendor pricing"})])
def wanderer(msgs):
    n[0] += 1; return Msg([Call(n[0], "search_docs", {"query": f"vendor pricing page {n[0]}"})])

impl = {"search_docs": tools.search_docs, "read_doc": tools.read_doc}
for name, fn in [("repeats the same search", repeater), ("searches forever with new words", wanderer)]:
    n[0] = 0
    _, trace, why = agent.run("x", "q", tools.SCHEMAS, impl, max_steps=6, max_repeats=2, model_fn=fn)
    print(f"{name:34} stopped by: {why:5}  after {len([t for t in trace if t[0] == 'search_docs'])} searches  ({trace[-1][1]})")
print("""
Limits every agent needs: a step cap, a repeat detector (same tool, same arguments), a token or money budget, and a
timeout per tool. When one fires, return what you have and say why, instead of failing silently.""")
