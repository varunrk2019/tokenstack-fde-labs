# Lab 7 bugs, explained

**b1_swallow.** Returning an empty string on error tells the model nothing, so it guesses (often an invented order). Fix: return the error text, e.g. "ERROR: order_id must look like ORD-1234, got '1002'". In an MCP server, raise `ToolError` with a helpful message; other exceptions are hidden as a crash so internals don't leak.

**b2_schema.** A free-text `reason` accepts anything, including "goodwill", which the policy doesn't allow. Fix: `Literal["return", "damaged", "late"]` (an enum in the JSON Schema), so the model sees the allowed values and bad ones are rejected before code runs.

**b3_cap.** The amount came from the model, and the model can be wrong or fooled (step 5's injected note asked for Rs 50,000 on a Rs 3,499 order). Fix: compare against the order value in code: `if amount <= 0 or amount > order["amount"]: raise ...`.

**b4_injection.** Text in the system prompt is treated as the developer's instructions. Pasting tool output there lets a customer's note speak with your authority. Fix: put tool output in a `tool` message tied to its call id, and still never let it trigger writes without code checks.
