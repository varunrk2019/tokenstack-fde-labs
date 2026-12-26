"""Exercise 2: an audit log of every tool call, with customer ids masked. Customers' security teams ask for this first."""
import json, os, time
import _path
from mcp_util import run_with_session, text_of

LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "audit.jsonl")


def mask(text):
    import re
    return re.sub(r"C-\d+", "C-**", text)


async def audited(s, name, args, who):
    t0 = time.time()
    r = await s.call_tool(name, args)
    rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "who": who, "tool": name, "args": args, "ok": not r.is_error,
           "ms": round((time.time() - t0) * 1000), "result": mask(text_of(r))[:200]}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return r


async def demo(s):
    await audited(s, "get_order", {"order_id": "ORD-1004"}, "agent:support-chat")
    await audited(s, "get_order", {"order_id": "ORD-9999"}, "agent:support-chat")

if os.path.exists(LOG):
    os.remove(LOG)
run_with_session(demo)
for line in open(LOG):
    r = json.loads(line); print(r["tool"], r["args"], "ok" if r["ok"] else "error", f"{r['ms']} ms", r["result"][:80].replace("\n", " "))
print("\nEach line: who, what, with which arguments, whether it worked, how long it took. Customer ids are masked.")
