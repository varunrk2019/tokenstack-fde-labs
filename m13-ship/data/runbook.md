# Runbook: ShopKart support agent (keep it next to the code; on-call reads it at 3 a.m.)

| Symptom | First check | Action |
|---|---|---|
| /readyz failing, replies erroring | model endpoint up? `curl $LLM_BASE_URL/models` | fail over to the backup model (lab 11), or set agent_enabled=false |
| Agent promising refunds it shouldn't | latest release? traces of the bad replies | set refunds_enabled=false now; roll back the release; add the case to the golden set |
| Latency p95 doubled | GPU queue length, prompt sizes in traces | scale out, or cut context; check for a looping agent (step limits) |
| Cost spike | tokens per request by route in traces | per-user caps (lab 9), find the route, roll back if a release caused it |
| Customer reports a leak of personal data | the request id in logs | agent_enabled=false, preserve logs, tell the customer's security contact, follow their incident process |

Flags live in data/flags.json (a config service in production). Every flag change is logged with who and why.
