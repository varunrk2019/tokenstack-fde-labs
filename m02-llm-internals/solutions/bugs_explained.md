# Bug fixes (try them first)

1. **Softmax:** `exp(1000)` overflows to infinity, and infinity / infinity is nan. Subtract the largest score first: `z = z - z.max()`. The probabilities don't change, because softmax only cares about differences between scores.
2. **Top-p:** `np.argsort(p)` sorts from least likely to most likely, so the filter kept the rarest words. Use `np.argsort(p)[::-1]`.
3. **KV cache:** each token stores a Key AND a Value, so multiply by 2: 2 x 32 x 8 x 128 x 2 bytes = 131,072 bytes = 128 KB per token. Without the 2, every capacity estimate is half the truth, which is exactly "20 chats planned, 10 fit".
4. **Context budget:** `reserve_for_answer` is never subtracted, so documents use the answer's room and the model gets cut off. `room = window - fixed_tokens - reserve_for_answer`: 8,000 - 2,000 - 1,500 = 4,500 tokens, so 4 documents of 1,000.
