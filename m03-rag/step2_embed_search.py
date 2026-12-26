"""Step 2: embed every chunk, then search by meaning. Saves the index to index.json for later steps."""
import sys
from rag import make_chunks, Index

chunks = make_chunks("section")
print(f"{len(chunks)} chunks. Embedding them (this calls the embedding model)...")
idx = Index(chunks)
idx.save("index.json")
print(f"saved index.json, vector length {len(idx.vecs[0])}\n")
for q in (sys.argv[1:] or ["my vpn says error 809", "someone stole my macbook", "how big can an attachment be"]):
    print(f"QUERY: {q}")
    for h in idx.search(q, k=3):
        print(f"   {h['score']:.3f}  {h['id']:12s} {h['text'][:70]!r}")
    print()
