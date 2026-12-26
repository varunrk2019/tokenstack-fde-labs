"""Step 1. Meaning search and keyword search fail on different questions. See it before fixing it."""
from hybrid import Hybrid, load_golden, relevant

h = Hybrid()
print(f"{len(h.chunks)} chunks indexed twice: once as embeddings, once as words.\n")
golden = {g["q"]: g for g in load_golden()}
questions = ["What does SC-2210 mean?", "SC-2201 when I connect to the VPN.",
             "Is there money for setting up a desk at my house?",
             "Who can I ring if my mobile is gone and I need to sign in again?"]
for q in questions:
    item = golden[q]
    print(f"Q ({item['kind']}): {q}")
    for name, hits in (("dense", h.dense_hits(q, 3)), ("bm25 ", h.sparse_hits(q, 3))):
        marks = " | ".join(f"{x['id']}{' OK' if relevant(item, x) else ''} ({x['score']})" for x in hits) or "(no word matched)"
        print(f"   {name}: {marks}")
    print()
print("With a real embedding model you will usually see this pattern: codes such as SC-2210 and SC-2201 look almost the same to an embedding model,")
print("so dense search mixes them up. Keyword search matches the exact token. For a paraphrase with")
print("no shared words, keyword search finds nothing useful and meaning search wins.")
