# Threat model: ShopKart support agent (fill in the blanks for your own project)

| Asset | Entry point | Threat (OWASP LLM Top 10, 2026) | Mitigation in this course |
|---|---|---|---|
| Customer personal data | Chat input, order records | Sensitive information disclosure (LLM02) | Mask before the model (step 1), output check (step 4), masked logs (lab 7 ex 2) |
| Refund money | Write tools | Excessive agency (LLM03), prompt injection (LLM01) | Least privilege, code caps, human approval (labs 5, 7) |
| System prompt and rules | Chat input | Hidden context exposure (LLM08) | No secrets in prompts, canary check (step 4) |
| Downstream DB and UI | Model output | Improper output handling (LLM10) | Parameterised SQL, allow-lists, HTML escaping (step 3) |
| Knowledge base | Uploaded or retrieved docs | Prompt injection (LLM01), vector and embedding weaknesses (LLM09) | Spotlighting, permission filters (lab 4), detector (step 2) |
| Budget and uptime | Any endpoint | Unbounded consumption (LLM06) | Rate limits, cost caps, step limits (step 6) |
| Third-party models and servers | Dependencies | Supply chain (LLM04) | Approved list, pinned versions, review MCP servers (lab 7) |
| Answers customers act on | Model output | Misinformation (LLM07) | Grounding, citations, evals (labs 3, 8) |
| Training and evaluation data | Files you fine-tune or test on | Data and model poisoning (LLM05) | Reviewed sources, an eval set the training data never touches (labs 8, 10) |
| Your project: ... | ... | ... | ... |
