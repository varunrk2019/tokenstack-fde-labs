# Lab 12 bugs, explained

**b1_tool_schema.** The SDK builds the tool's JSON schema from the type hints. With no hint, `order_id` has no type, so the model may send a number, a list or an object. Type every parameter, and use `Literal[...]` for fixed choices (lab 7).

**b2_guard.** The comparison is backwards: normal messages trip the guardrail and attacks pass. A one-character bug like this is why guardrails need their own tests with known attacks and known normal messages (lab 9 step 2).

**b3_instructions.** Anything in the instructions can leak (lab 9 step 6) and lands in every trace and log. Keep secrets in the tool's own configuration, read from a secret store; the model only needs to know the tool exists.

**b4_cost.** An agent run is several model calls, and each one resends the growing conversation. Counting only the last call missed more than half the cost here: $0.001520 instead of $0.003340.
