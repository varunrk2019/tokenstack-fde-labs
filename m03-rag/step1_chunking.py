"""Step 1: chunking. How you cut documents decides what retrieval can find."""
from rag import load_docs, chunk_fixed, chunk_by_section

doc = load_docs()["laptop"]
fixed = chunk_fixed(doc, size=200, overlap=0)
section = chunk_by_section(doc)
print(f"laptop.md is {len(doc)} characters.\n")
print(f"FIXED 200 characters, no overlap -> {len(fixed)} chunks. Look where the cuts fall:")
for i, c in enumerate(fixed):
    print(f"  [{i}] ...{c[-45:]!r}")
print("\nA cut can split 'The employee pays nothing for the first loss' from the sentence that gives it meaning.")
print(f"\nBY SECTION -> {len(section)} chunks, each starting with the document title:")
for i, c in enumerate(section):
    print(f"  [{i}] {c[:90]!r}...")
ov = chunk_fixed(doc, size=200, overlap=50)
print(f"\nFIXED 200 with 50 overlap -> {len(ov)} chunks (each boundary sentence appears in two chunks).")
total = sum(len(c) for c in ov)
print(f"Cost of overlap: {total} characters stored vs {len(doc)} original = {total/len(doc):.2f}x")
