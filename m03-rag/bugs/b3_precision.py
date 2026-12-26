"""BUG 3. Our dashboard says Precision@5 is 100% even though 4 of the 5 results are junk."""


def precision_at_k(retrieved_docs, relevant_docs, k):
    top = retrieved_docs[:k]
    hits = sum(d in relevant_docs for d in top)
    return hits / len(relevant_docs)
