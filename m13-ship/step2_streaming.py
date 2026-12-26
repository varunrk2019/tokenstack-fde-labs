"""Step 2. Streaming over HTTP (server-sent events): the browser shows words as they arrive, so the wait the user
feels is the time to the first word, not the whole reply. Starts the real server on port 8781 for this test."""
import json, threading, time
import httpx, uvicorn
from app import app

server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8781, log_level="warning"))
threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(0.05)

for path in ("/chat/stream",):
    t0 = time.perf_counter(); first = None; words = []
    with httpx.stream("POST", "http://127.0.0.1:8781" + path, json={"message": "Explain what an invoice is in about 150 words.", "customer_id": "C-04"}, timeout=30) as r:
        for line in r.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]": continue
            if first is None: first = time.perf_counter() - t0
            words.append(json.loads(line[6:])["t"])
    total = time.perf_counter() - t0
    print(f"first words after {first * 1000:.0f} ms; all {len(words)} chunks after {total * 1000:.0f} ms")
    print("text starts:", "".join(words)[:70], "...")
server.should_exit = True
print("\nThe user sees text after the first number, not the second. Behind a proxy or load balancer, turn off response")
print("buffering for this path, or the stream arrives in one lump at the end.")
