"""Step 3: retrieve, then answer with citations, and refuse when the knowledge base has nothing."""
import os, sys
from rag import Index, answer, make_chunks

idx = Index.load("index.json") if os.path.exists("index.json") else Index(make_chunks())
for q in (sys.argv[1:] or ["Do I have to pay if my laptop is stolen?", "What is the parental leave policy?"]):
    r = answer(q, idx, k=3, min_score=0.0)
    print(f"Q: {q}")
    print(f"retrieved: {[ (h['id'], h['score']) for h in r['hits']]}")
    print(f"A: {r['answer'].strip()}")
    print(f"citations: {r['citations']}   invalid citations: {r['bad_citations'] or 'none'}\n")
print("Try a score threshold so weak matches never reach the model, e.g. answer(q, idx, min_score=0.5).")
print("Find a good threshold for YOUR embedding model in step 4's output (scores of relevant vs irrelevant hits).")
