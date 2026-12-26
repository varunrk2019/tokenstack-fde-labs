# Bug fixes for bugs/ (try them first)

1. **Calculator:** `ast.Div` mapped to `operator.floordiv`, which drops the decimals: 950 x 100 = 95,000, and 95,000 // 2,600 = 36 instead of 36.54. Map it to `operator.truediv`. Lesson: when a tool is wrong, the agent is confidently wrong. Test tools on their own.
2. **Duplicates:** the key is the email, but L10 used a different address. Key on what identifies the person: `(name.lower(), company.lower())`, and in real life also a fuzzy match on name plus email domain. Lesson: dedupe on identity, not on one field.
3. **Metrics:** precision and recall are swapped. Precision = TP / (TP + FP), recall = TP / (TP + FN). With 1 TP, 2 FP, 1 FN: precision 1/3 = 33%, recall 1/2 = 50%. Lesson: write the definition next to the code.
4. **Trimming:** `pop(0)` removes the system message first, so the rules vanish. Keep `messages[0]` aside and trim only the rest. Lesson: the system prompt is never part of the budget you cut.
