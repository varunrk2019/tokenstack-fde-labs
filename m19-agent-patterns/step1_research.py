"""Step 1. A research agent: search, read the most relevant documents, answer with citations. Then check in code that
every citation points to a document the agent actually read."""
import json, re
import agent, tools
from common.llm import USAGE
SYSTEM = "You are a research assistant. Use search_docs, then read_doc on the most relevant results. Answer with a citation [D#] for every fact. Prefer the newest source."
q = "What do Vendor A and Vendor B charge for vector storage, and which offers an India region?"
answer, trace, why = agent.run(SYSTEM, q, tools.SCHEMAS, {"search_docs": tools.search_docs, "read_doc": tools.read_doc})
for t in trace:
    if t[0] != "answer": print(f"   {t[0]:12} {t[1][:60]:62} -> {t[2][:60]}" if len(t) > 2 else f"   {t[0]}: {t[1]}")
print(f"\nstopped because: {why}\n{answer}")
read = {json.loads(t[1])["doc_id"] for t in trace if t[0] == "read_doc"}
cited = set(re.findall(r"\[(D\d+)\]", answer or ""))
print(f"\ncited {sorted(cited)}; read {sorted(read)}; every citation was read: {cited <= read}")
print(f"model calls {USAGE['calls']}, tokens {USAGE['prompt_tokens'] + USAGE['completion_tokens']}")
print("What it didn't check: Vendor A's regions are in D5, which it never read, so it can't say Vendor A lacks an India region.")
print("A good answer says what it didn't find. Exercise 2 adds a check-and-retry step for exactly this.")
