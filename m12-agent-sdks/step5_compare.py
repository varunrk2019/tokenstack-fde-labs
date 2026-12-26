"""Step 5. Which framework for this customer? Score options against the customer's own priorities, with weights
you agree with them. The scores below are this course's judgement for a typical support agent; change them."""
CRITERIA = {  # weight: how much this customer cares, 1 to 5
    "can run on-prem or in any cloud": 5, "any model provider": 4, "human approval + resume": 5,
    "team already knows it": 3, "tracing built in": 3, "small surface to audit": 4,
}
OPTIONS = {  # 1 (poor) to 5 (strong) per criterion, same order as CRITERIA
    "Plain Python + MCP tools": [5, 5, 3, 4, 2, 5],
    "LangGraph": [5, 5, 5, 3, 4, 3],
    "OpenAI Agents SDK": [4, 4, 3, 3, 4, 4],
    "Google ADK": [4, 4, 3, 2, 4, 3],
    "Cloud agent service (Bedrock AgentCore, Google Agent Runtime, Microsoft Foundry)": [2, 3, 3, 2, 5, 2],
}
w = list(CRITERIA.values()); top = sum(5 * x for x in w)
print(f"weights: {dict(CRITERIA)}\n")
rows = []
for name, s in OPTIONS.items():
    total = sum(a * b for a, b in zip(w, s))
    rows.append((total, name, s))
for total, name, s in sorted(rows, reverse=True):
    print(f"{total:>3}/{top}  {name}")
best = max(rows)
print(f"\nWorked for the top option: " + " + ".join(f"{a}x{b}" for a, b in zip(w, best[2])) + f" = {best[0]}")
print("\nThe point isn't the number: it's that the customer sees why. Their 'on-prem or any cloud' and 'human approval'")
print("weights decide it. A team on Google Cloud with no approval step might reasonably pick ADK and Agent Runtime.")
print("Whatever you pick, keep business logic and tools outside the framework (shop.py, MCP) so you can switch.")
