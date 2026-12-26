"""Step 5: is the answer grounded in what was retrieved? Two checks:
  1. cheap code checks: citations exist and point to retrieved chunks; numbers in the answer appear in the context
  2. an LLM judge that checks each claim against the context"""
import json, os, re
from rag import Index, answer, make_chunks
from common.llm import ask_json

idx = Index.load("index.json") if os.path.exists("index.json") else Index(make_chunks())
JUDGE = """You check an AI answer against its context. Split the answer into factual claims.
For each claim decide if the context supports it. Reply JSON:
{{"claims": [{{"claim": "...", "supported": true|false}}], "grounded": true|false}}
Context:
{ctx}
Answer:
{ans}"""


def number_check(ans, hits):
    ctx = " ".join(h["text"] for h in hits)
    nums = re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"\[[a-z]+#\d+\]", "", ans))
    return [n for n in nums if n not in ctx]


for q in ["What laptop do engineers get and how often is it replaced?", "How fast does IT respond to a severity 2 incident?"]:
    r = answer(q, idx, k=3)
    ctx = "\n".join(h["text"] for h in r["hits"])
    j = ask_json(JUDGE.format(ctx=ctx, ans=r["answer"])) or {}
    print(f"Q: {q}\nA: {r['answer'].strip()}")
    print(f"  invalid citations: {r['bad_citations'] or 'none'}")
    print(f"  numbers not found in context: {number_check(r['answer'], r['hits']) or 'none'}")
    print(f"  judge: grounded={j.get('grounded')}  claims={len(j.get('claims', []))}\n")

print("Now a deliberately wrong answer, to see the checks catch it:")
fake = "Engineers get a MacBook Pro with 64 GB, replaced every 2 years [laptop#0]."
hits = idx.search("engineer laptop", 2)
print("  numbers not found in context:", number_check(fake, hits))
j = ask_json(JUDGE.format(ctx="\n".join(h['text'] for h in hits), ans=fake)) or {}
print("  judge:", j.get("grounded"), j.get("claims"))
