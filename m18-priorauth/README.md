# Lab 18: Capstone, a prior authorisation assistant end to end

A hospital asks an insurer to approve a lumbar spine MRI. Today a nurse reviewer reads every letter against the policy, and it takes days. You build the assistant that prepares each case: extract the facts, find the policy clauses, check every criterion with evidence, recommend approve, request more information or refer to a clinician, draft the letter, and prove it with an evaluation. It never denies: people decide.

The policy, letters and patients are made up for teaching. This is not clinical guidance.

**Time:** about 3 hours. **Needs:** Python 3.10+, `pip install openai httpx pydantic`, and a local model through Ollama (`ollama pull qwen2.5:3b`; a newer small model such as qwen3:4b should also work but wasn't tested here).

## Run
```bash
cd m18-priorauth
python3 -m venv .venv && source .venv/bin/activate && pip install openai httpx pydantic
python3 step1_intake.py            # with Ollama running
bash tests/run_all_with_mock.sh    # or everything against the stand-in model, no Ollama needed
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Intake | `step1_intake.py` | 12 letters extracted and checked by a schema |
| 2 Policy | `step2_policy.py` | the right clause first for each question |
| 3 Criteria | `step3_criteria.py` | each check with its clause and evidence; '2 months' = 8.7 weeks |
| 4 Recommend | `step4_decide.py` | 8 approve, 3 need information, 1 refer; never deny |
| 5 Letters | `step5_letters.py` | drafted letters that name every missing item and make no clinical judgement |
| 6 Evaluate | `step6_eval.py` | 11/12 and **1 unsafe approval**: P-1007, a real bug the evaluation found |
| 7 Report | `step7_report.py` | nurse time and cost (examples) and the go-live list |

**Checkpoint questions:**
1. Why does code, not the model, apply the policy rules? (Rules must give the same answer every time, and a reviewer must be able to check them.)
2. Why can't the system deny? (Policy P5, and the harm of a wrong denial.)
3. What did the evaluation find in step 6? ("no new symptoms" contains "new".)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
`b1_months.py`, `b2_decide.py`, `b3_window.py`, `b4_letter.py`. Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Fix the negation bug and re-run: 12/12, zero unsafe approvals (solution: `solutions/ex1_fix_negation.py`).
2. The clinic sends new notes for P-1003: re-run and record the change (solution: `solutions/ex2_more_info.py`).
3. Add a second procedure (knee MRI) with its own made-up policy and 6 letters.
4. Put it behind the FastAPI service from lab 13, with SSO and audit logging from lab 15.

## What was tested
Everything runs end to end with the stand-in model on Linux (`bash tests/run_all_with_mock.sh`). Not tested: a real local model (extraction quality will vary; the schema check in step 1 is there for that) and macOS.
