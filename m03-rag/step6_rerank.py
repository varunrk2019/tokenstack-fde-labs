"""Step 6: rerank. Retrieve 8 candidates cheaply, then score each against the question and keep the best 3."""
import json
from rag import Index, make_chunks
from common.llm import ask_json

GOLD = [g for g in json.load(open("data/golden.json")) if g["docs"]]
idx = Index(make_chunks("fixed", size=200, overlap=0))      # small chunks: more candidates, noisier ranking


def rerank(q, cands, keep=3):
    scored = []
    for c in cands:
        out = ask_json(f'Rate how well this passage answers the question, 0 to 10. Reply JSON {{"score": n}}.\n'
                       f"Question: {q}\nPassage: {c['text']}") or {}
        try: s = float(out.get("score", 0))
        except (TypeError, ValueError): s = 0.0
        scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    return [c for s, c in scored[:keep]]


def p_at_3(get):
    tot = 0
    for g in GOLD:
        top = get(g["q"])
        tot += sum(h["doc"] in g["docs"] for h in top) / 3
    return tot / len(GOLD)


before = p_at_3(lambda q: idx.search(q, 3))
after = p_at_3(lambda q: rerank(q, idx.search(q, 8)))
print(f"Precision@3 without reranking: {before:.2f}")
print(f"Precision@3 with reranking:    {after:.2f}")
print(f"Cost: reranking made {len(GOLD) * 8} extra model calls for {len(GOLD)} questions (8 per question).")
print("In production use a small cross-encoder reranker (for example a BGE reranker) instead of a chat model: much faster and cheaper.")
