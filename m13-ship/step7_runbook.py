"""Step 7. When something goes wrong in production: a kill switch that works in seconds, and a runbook.
This flips the flags file and shows the service change behaviour with no deploy."""
import json, os, time
from fastapi.testclient import TestClient
from app import app
import flags

c = TestClient(app)
q = {"message": "I want a refund for ORD-1004", "customer_id": "C-04"}


def setf(**kw):
    d = json.load(open(flags.PATH)); d.update(kw); json.dump(d, open(flags.PATH, "w")); time.sleep(0.02)
    os.utime(flags.PATH)


print("normal:          ", c.post("/chat", json=q).json()["reply"][:100])
setf(refunds_enabled=False)
print("refunds off:     ", c.post("/chat", json=q).json()["reply"][:120])
setf(agent_enabled=False)
print("agent paused:    ", c.post("/chat", json=q).json()["reply"][:100])
setf(refunds_enabled=True, agent_enabled=True)
print("back to normal:  ", c.post("/chat", json=q).json()["reply"][:100])
print()
print(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "runbook.md")).read())
