# Lab 9: AI security and guardrails

You build the guard layer around a support assistant: mask personal data, catch prompt injection, handle model output safely, cap spending, and run a red-team suite. Every step is plain Python you can read; a deliberately weak "toy model" falls for every attack so the attacks are reproducible.

**Time:** about 2.5 hours. **Needs:** Python 3.10+. Only exercise 2 calls a model (Ollama or the course stand-in).

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m09-security
python3 -m venv .venv && source .venv/bin/activate
pip install openai httpx
```
For exercise 2 with a real model, run Ollama (`ollama serve`, `ollama pull llama3.2:3b`) as in lab 1, or use the stand-in: `python3 tests/mock_llm_server.py 8765 &` and `export LLM_BASE_URL=http://localhost:8765/v1`.

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 PII masking | `python3 step1_pii.py` | precision 0.91, recall 0.83 on 20 cases; masked text, model reply, refilled reply |
| 2 Injection detector | `python3 step2_injection.py` | at threshold 3: 11/20 attacks caught, 0/20 false alarms; the 5 attacks it misses |
| 3 Output handling | `python3 step3_output_handling.py` | f-string SQL returns all 3 orders, parameterised returns none; escaped HTML |
| 4 Guard pipeline | `python3 step4_pipeline.py` | each attack blocked, with the log line saying which guard did it |
| 5 Red team suite | `python3 step5_red_team.py` | 9 of 10 attacks succeed with no guards (90%), 0 with guards |
| 6 Rate and cost limits | `python3 step6_limits.py` | 5 of 8 burst requests allowed; 250 requests a day per user at the example price |
| 7 Threat model | `python3 step7_threat_model.py` | the OWASP LLM Top 10 table for this agent, with a blank row for yours |

**Checkpoint questions (answer before moving on):**
1. Step 1: why is the reply re-filled after the model, not before? (Answer: the model and its provider's logs never see the real values.)
2. Step 2: why not set the threshold to 1? (It flags 2 of 20 normal messages; on 10,000 messages a day that's about 1,000 angry customers.)
3. Step 5: the guards score 0%. What does that prove, and what doesn't it? (It proves the guards catch these 10 attacks on a model that always falls for them. It says nothing about new attacks or real models.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_card.py`: tracking numbers get masked as cards.
- `b2_mask.py`: two phone numbers come back as one.
- `b3_sql.py`: model output changes the SQL.
- `b4_leak.py`: a partial system prompt leak gets through.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Add UPI ids and bank account numbers and stop flagging landlines; get precision and recall to 1.00 on the 20 cases (solution: `solutions/ex1_more_pii.py`). Then write 5 new cases it gets wrong.
2. Add a model-based second opinion to the injection check and decide when it should fail open or closed (solution: `solutions/ex2_llm_judge_guard.py`).
3. Install Microsoft Presidio (`pip install presidio-analyzer`, plus a spaCy model) and compare it with step 1's rules on the same 20 cases. Not tested here.
4. Run garak or PyRIT against your lab 1 agent on Ollama. Not tested here.

## What this lab covers for interviews
OWASP Top 10 for LLM apps (2026): prompt injection, sensitive data disclosure, excessive agency, supply chain, data and model poisoning, unbounded consumption, misinformation, hidden context exposure, vector and embedding weaknesses, improper output handling. Layered defence: no single guard is enough, so mask, detect, limit privileges, check in code, and log.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 and the course stand-in (`bash tests/run_all_with_mock.sh`). Not tested: a real model for exercise 2, macOS, Presidio, garak, PyRIT.
