"""Step 7: multi-turn questions. 'What about contractors?' means nothing to a search engine on its own.
Rewrite the follow-up into a standalone question using the chat history, then retrieve."""
import os
from rag import Index, make_chunks, answer
from common.llm import ask

idx = Index.load("index.json") if os.path.exists("index.json") else Index(make_chunks())
history = [("user", "How do I install the VPN on my Mac?"),
           ("assistant", "Download SecureConnect from the Self-Service portal and approve the system extension [vpn#1].")]
follow_up = "What about contractors?"

print("Searching with the raw follow-up:")
for h in idx.search(follow_up, 3): print(f"   {h['score']:.3f} {h['id']}")

hist = "\n".join(f"{r}: {t}" for r, t in history)
standalone = ask(f"Rewrite the last question so it can be understood without the conversation. Reply with the question only.\n\n"
                 f"Conversation:\n{hist}\n\nLast question: {follow_up}").strip()
print(f"\nRewritten: {standalone!r}")
for h in idx.search(standalone, 3): print(f"   {h['score']:.3f} {h['id']}")
r = answer(standalone, idx, k=3)
print("\nA:", r["answer"].strip())
