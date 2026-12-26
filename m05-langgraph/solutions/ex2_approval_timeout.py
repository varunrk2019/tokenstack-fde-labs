"""Exercise 2: approvals that nobody answers. Find threads paused for too long and list them for a reminder."""
import _path, time
from langgraph.checkpoint.memory import MemorySaver
from graph import build_graph

app = build_graph(MemorySaver())
started = {}
for tid, text in [("T2", "The smartphone in ORD-1002 arrived with a cracked screen!"),
                  ("T6", "The monitor in ORD-1006 is broken, the stand snapped in the box."),
                  ("T1", "My headphones from ORD-1001 are fine but I changed my mind. Can I return them?")]:
    cfg = {"configurable": {"thread_id": tid}}
    app.invoke({"ticket": text, "log": []}, cfg)
    started[tid] = time.time() - (5 * 3600 if tid == "T6" else 600)      # pretend T6 has waited 5 hours

LIMIT_H = 4
for tid, t0 in started.items():
    st = app.get_state({"configurable": {"thread_id": tid}})
    if st.next:
        waited = (time.time() - t0) / 3600
        flag = "REMIND the lead" if waited > LIMIT_H else "ok"
        print(f"{tid}: waiting at {st.next[0]} for {waited:.1f} h, Rs {st.values['decision']['amount']:,} -> {flag}")
    else:
        print(f"{tid}: finished, nothing to do")
print("\nIn production the start time comes from the checkpoint's own timestamp and a scheduled job runs this check.")
