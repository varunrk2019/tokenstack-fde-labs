# Bug fixes (try them first)

1. **Chunking:** `while start + size <= len(text)` stops before the last partial piece, so the end of every long document is never indexed. Loop `while start < len(text)`, and stop after the chunk that reaches the end. A classic: the eval set must include questions about the ends of documents.
2. **Search:** it ranks by raw dot product, which grows with vector length. Normalise both vectors (cosine similarity): the short chunk scores 1.0, the long one 0.6. Some embedding models return unit vectors already; never assume it.
3. **Precision@k:** divides by the number of relevant documents. Precision@k = relevant hits in the top k / k. Here 1 / 5 = 0.2. (Dividing by the number of relevant documents is recall.)
4. **Citations:** it checks against every id in the index, so a citation to a chunk the model never saw passes. Check against the ids you actually retrieved for this question: the model can only be grounded in what it was given.
