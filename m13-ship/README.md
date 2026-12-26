# Lab 13: Ship and run it

The support agent becomes a real web service: health and readiness checks, request ids, JSON logs, input limits, an ownership check, streaming, settings from the environment, a hardened Dockerfile, a CI pipeline with an eval gate, a canary rollout with a statistical rule, and a kill switch with a runbook.

**Time:** about 2.5 hours. **Needs:** Python 3.10+ and the packages in `requirements.txt`. Docker Desktop for the container commands (optional).

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m13-ship
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=qwen2.5:3b     # Ollama
# or the stand-in: python3 tests/mock_llm_server.py 8765 & ; export LLM_BASE_URL=http://localhost:8765/v1 LLM_MODEL=mock
uvicorn app:app --port 8000      # optional: run it for real, then curl localhost:8000/healthz
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 API | `python3 step1_api.py` | 200s, a 422 for a bad customer id, a 413 for a long message, the injection blocked, and C-01 getting nothing about C-04's order |
| 2 Streaming | `python3 step2_streaming.py` | first words in a fraction of the total time |
| 3 Settings | `python3 step3_settings.py` | start-up refused without LLM_BASE_URL; the key logged as ***0abc |
| 4 Container | `python3 step4_container.py` | 7 PASS lines for the Dockerfile rules |
| 5 CI | `python3 step5_ci.py` | lint, unit tests, eval gate 5/5, build |
| 6 Canary | `python3 step6_canary.py` | good release promoted, bad one rolled back at 5%, a slightly worse one caught only at 50% |
| 7 Runbook | `python3 step7_runbook.py` | the reply changes as flags flip, with no deploy; the runbook |

The answers from the stand-in are canned; with Ollama the wording changes, and the eval gate in step 5 may fail. That's the gate doing its job: read which case failed.

**Checkpoint questions:**
1. Step 1: why is the ownership check in code and not in the prompt? (A prompt can be argued with; and the model should never see data the user may not see.)
2. Step 1: what's the difference between /healthz and /readyz? (Alive versus able to serve; a load balancer stops traffic on the second, an orchestrator restarts on the first.)
3. Step 6: why did the 1.8% release survive two stages? (Telling 1.0% from 1.8% needs about 3,400 requests per side.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_ownership.py`: anyone can read anyone's order.
- `b2_ready.py`: readiness says yes when the model is down.
- `b3_startup_log.py`: the API key in the logs.
- `b4_dockerfile.txt`: three problems in one Dockerfile.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Measure how often hourly checking rolls back a good release (solution: `solutions/ex1_peeking.py`).
2. Take the customer id from a signed token, and see a forged one rejected (solution: `solutions/ex2_token_auth.py`). Wire it into `app.py`.
3. Build and run the image with Docker Desktop, pointing it at Ollama on your laptop. Not tested here (no Docker).
4. Push the folder to a GitHub repo and watch `.github/workflows/ci.yml` run. Not tested here.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 and the pinned packages against the stand-in (`bash tests/run_all_with_mock.sh`). Not tested: Docker builds, GitHub Actions, a real model, macOS.
