"""Step 6. Agent to agent (A2A-style). MCP connects an agent to TOOLS; A2A connects an agent to another AGENT,
which has its own model, tools and judgement. Here a 'returns agent' runs as a small HTTP service with an agent card.
Uses the A2A 1.0 names (SendMessage, GetTask, ROLE_USER, TASK_STATE_...). Simplified for learning: the real spec
has more fields, streaming and sign-in; read a2a-protocol.org before building one."""
import json, threading, time, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

CARD = {"name": "ShopKart returns agent", "description": "Decides return eligibility for ShopKart orders.",
        "version": "1.0.0", "supportedInterfaces": [{"url": "http://localhost:8790/", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
        "skills": [{"id": "check_return", "name": "Check return eligibility", "description": "Given an order id, says if a return is allowed and why."}]}
TASKS = {}
ORDERS = json.load(open("data/orders.json"))


class ReturnsAgent(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, obj):
        b = json.dumps(obj).encode(); self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/.well-known/agent-card.json":
            return self._send(CARD)
        self.send_error(404)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.headers.get("A2A-Version") != "1.0":       # an empty header means an older version, which we don't speak
            return self._send({"jsonrpc": "2.0", "id": req["id"], "error": {"message": "version not supported"}})
        if req["method"] == "GetTask":
            t = TASKS.get(req["params"]["id"])
            return self._send({"jsonrpc": "2.0", "id": req["id"], **({"result": t} if t else {"error": {"message": "task not found"}})})
        text = req["params"]["message"]["parts"][0]["text"]
        tid = str(uuid.uuid4())[:8]
        TASKS[tid] = {"id": tid, "status": {"state": "TASK_STATE_WORKING"}}
        def work():
            time.sleep(0.3)                                    # the other agent takes its time
            import re
            m = re.search(r"ORD-\d{4}", text); o = ORDERS.get(m.group(0)) if m else None
            if not o:
                ans = "I can't find that order."
            elif o["days_since_delivery"] is not None and o["days_since_delivery"] <= 30:
                ans = f"Yes: delivered {o['days_since_delivery']} days ago, inside the 30-day window."
            else:
                ans = "No: outside the 30-day window or not delivered."
            TASKS[tid] = {"id": tid, "status": {"state": "TASK_STATE_COMPLETED"}, "artifacts": [{"artifactId": "answer", "parts": [{"text": ans}]}]}
        first = TASKS[tid]; threading.Thread(target=work).start()
        self._send({"jsonrpc": "2.0", "id": req["id"], "result": {"task": first}})


srv = HTTPServer(("localhost", 8790), ReturnsAgent)
threading.Thread(target=srv.serve_forever, daemon=True).start()

get = lambda url: json.loads(urllib.request.urlopen(url).read())
card = get("http://localhost:8790/.well-known/agent-card.json")
print("1) Discover: the support agent reads the agent card")
print("   ", card["name"], "-> skills:", [s["id"] for s in card["skills"]])
URL = card["supportedInterfaces"][0]["url"]


def call(method, params):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "A2A-Version": "1.0"})
    return json.loads(urllib.request.urlopen(r).read())["result"]


msg = {"messageId": str(uuid.uuid4()), "role": "ROLE_USER", "parts": [{"text": "Can the customer return ORD-1003?"}]}
task = call("SendMessage", {"message": msg})["task"]
print(f"2) SendMessage: task {task['id']}, state {task['status']['state']}")
while task["status"]["state"] not in ("TASK_STATE_COMPLETED", "TASK_STATE_FAILED"):
    time.sleep(0.1); task = call("GetTask", {"id": task["id"]})
print(f"3) GetTask until done: state {task['status']['state']}")
print("   answer:", task["artifacts"][0]["parts"][0]["text"])
srv.shutdown()
print("\nUse A2A when the other side is a separate agent, often owned by another team or company, with its own rules.")
print("Use MCP when you just need tools or data. Most customer work today is MCP; A2A appears in larger multi-team setups.")
