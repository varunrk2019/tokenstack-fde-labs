# Lab 19: Interview-pattern agents

The agents that "build an agent" interviews and take-homes ask for: a research agent that cites what it read, an agent loop with real limits, a text-to-SQL agent that checks its own results, and a self-improving loop that can't fool itself. Plus how to evaluate the path an agent took, and the rubric interviewers grade against.

**Time:** about 2.5 hours. **Needs:** Python 3.10+, `pip install openai httpx pydantic`, and Ollama with a tool-calling model (`ollama pull qwen2.5:3b`; newer small models should work but weren't tested here).

## Run
```bash
cd m19-agent-patterns
python3 -m venv .venv && source .venv/bin/activate && pip install openai httpx pydantic
python3 step1_research.py           # with Ollama running
bash tests/run_all_with_mock.sh     # or everything against the stand-in model
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Research agent | `step1_research.py` | search, read 3 documents, an answer where every citation was read |
| 2 Limits | `step2_limits.py` | a repeating agent stopped by the repeat check; a wandering one by the step cap |
| 3 SQL agent | `step3_sql_agent.py` | 0 rows for 'Bangalore', a look at real cities, then 2300 for 'Bengaluru' |
| 4 Self-improving | `step4_improve.py` | 8 kept changes, validation 100%, test 90% on phrasings it never saw |
| 5 Trajectories | `step5_trajectories.py` | steps, errors, empty results and citations per agent |
| 6 Rubric | `step6_rubric.py` | 92.5/100, with thin eval cases as the gap |

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
`b1_repeat.py`, `b2_cites.py`, `b3_guard.py`, `b4_split.py`. Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Five test questions per agent (solution: `solutions/ex1_more_cases.py`).
2. A coverage check after the research answer, with one targeted retry (solution: `solutions/ex2_check_and_retry.py`).
3. Timed practice: ask a friend or any chat assistant for a 60-minute "build an agent" mock, then score yourself with step 6.

## What was tested
Everything runs end to end with the stand-in model on Linux. Not tested: a real local model, where tool-calling reliability varies by model, which is what the limits in step 2 are for.
