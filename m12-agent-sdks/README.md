# Lab 12: Agent frameworks and cloud platforms

The same ShopKart support agent, built four ways: plain Python, the OpenAI Agents SDK with tools, with handoffs between agents, and with guardrails. Then you score frameworks against a customer's priorities, make the agent portable with a model gateway, and map the managed platforms (AWS, Google Cloud, Microsoft) onto the same building blocks.

**Time:** about 2 hours. **Needs:** Python 3.10+, `openai`, `openai-agents`, and Ollama on your laptop (or the course stand-in).

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m12-agent-sdks
python3 -m venv .venv && source .venv/bin/activate
pip install openai httpx openai-agents==0.29.0
ollama serve &      # in another terminal: ollama pull qwen2.5:3b
# or the stand-in: python3 tests/mock_llm_server.py 8765 & ; export LLM_BASE_URL=http://localhost:8765/v1
```
The Agents SDK talks to OpenAI's servers by default and sends traces there. `sdk.py` points it at your local endpoint and turns tracing off.

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Plain Python | `python3 step1_plain.py` | 2 tool calls, an answer after 3 model calls, and the line count |
| 2 Agents SDK | `python3 step2_agents_sdk.py` | the schema the SDK wrote from your type hints; the same tool calls |
| 3 Handoffs | `python3 step3_handoffs.py` | the refund question goes to refunds_agent, the status question to order_status_agent |
| 4 Guardrails | `python3 step4_guardrails.py` | the injection is stopped before the model runs |
| 5 Compare | `python3 step5_compare.py` | weighted scores with the arithmetic for the top one |
| 6 Portable | `python3 step6_portable.py` | the first provider fails, the gateway falls back to the second |
| 7 Cloud map | `python3 step7_cloud_map.py` | the building blocks on AWS, Google Cloud, Microsoft and do-it-yourself |

With a real model on Ollama, small models sometimes skip a tool or hand off to the wrong agent. Note how often, out of 10 runs: that's the case for evals (lab 8).

**Checkpoint questions:**
1. Step 2: what did you give up compared with step 1? (Seeing and controlling the loop; exercise 2 gets visibility back.)
2. Step 3: when is a second agent worth it? (When its tools or permissions differ, as with the order agent that can't refund.)
3. Step 4: why `run_in_parallel=False`? (By default the model call starts at the same time as the guardrail, so you pay for it, and a tool may already have run.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_tool_schema.py`: the model sends the order id in odd shapes.
- `b2_guard.py`: normal messages are blocked, attacks pass.
- `b3_instructions.py`: a secret in the prompt.
- `b4_cost.py`: the run's cost is less than half of what it should be.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. A refund tool whose limits live in code, with approval above Rs 5,000 and an idempotency key (solution: `solutions/ex1_approval_tool.py`). Give it to the refunds agent.
2. See every model call the SDK makes without sending traces anywhere (solution: `solutions/ex2_tracing.py`).
3. Rebuild step 3 in Google ADK (`pip install google-adk`) or LangGraph, keeping `shop.py` unchanged. Not tested here.
4. Fill in the last column of `data/cloud_map.md` for a customer you know.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11, openai-agents 0.29.0 and the course stand-in (`bash tests/run_all_with_mock.sh`). Not tested: a real model, macOS, Google ADK, any cloud platform. The platform table reflects public docs as of late 2026; check before quoting it.
