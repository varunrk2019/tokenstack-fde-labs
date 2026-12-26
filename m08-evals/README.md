# Lab 8: Evals, observability and LLMOps

**What you build.** A golden set of 30 support tickets, code checks, an LLM judge and how to measure whether to trust it (Cohen's kappa), a paired comparison of two prompt versions with a bootstrap interval, a tracer with p50/p95 latency and cost, a CI regression gate, and a week of production monitoring with drift alerts.

**Why an FDE needs it.** "How do you know it works?" is the question every customer and interviewer asks. Evals are how you prove a change helped, stop regressions, and keep quality up after launch.

**Time.** About 2.5 hours.

## Words used here
- **Golden set**: questions or tickets with agreed right answers (or required points), kept fixed so runs are comparable.
- **Code check**: an exact, cheap rule (category matches, required phrase present, forbidden phrase absent, length).
- **LLM judge**: a model that grades outputs against a rubric. Useful, biased, and must be checked against people.
- **Cohen's kappa**: agreement between two graders after removing agreement expected by chance. Above 0.6 usable, above 0.8 strong.
- **Paired comparison / bootstrap**: compare two systems on the same items; resample those items many times to get a range for the difference.
- **Trace / span**: a record of one request and each step inside it, with timing, tokens and errors.
- **p50 / p95**: the time half the requests beat; the time 95% beat.
- **Regression gate**: a check in CI that blocks a merge when quality drops.
- **Drift**: the mix or nature of real traffic changing from what you tested.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m08-evals
uv venv && source .venv/bin/activate && uv pip install -e .
ollama pull qwen2.5:3b       # steps 3, 5 and exercise 1 use the model; the rest is plain Python
```

## Steps and checkpoints
1. **step1_dataset**: what a golden item holds. Checkpoint: one item = 3.3 points of pass rate.
2. **step2_code_checks**: v1 passes 18/30 (60%), v2 26/30 (87%); v2's four failures listed.
3. **step3_llm_judge**: live judge on 5 replies, then recorded judge vs a person: 25/30 agree, kappa 0.634. Checkpoint: work the kappa arithmetic on paper.
4. **step4_compare**: v2 better on 11, worse on 3; difference +26.7%, interval +3.3% to +46.7%. Also latency and tokens went up.
5. **step5_tracing**: 10 requests traced; p50/p95; example cost arithmetic. Checkpoint: open data/traces.jsonl and find the model spans.
6. **step6_ci_gate**: both runs are BLOCKED by a forbidden promise, even v2 with the higher pass rate. Checkpoint: explain why that's right.
7. **step7_online**: a UPI outage on day 5 raises payment tickets and thumbs-down; alerts fire; 52 conversations a week go to review.

## Find the bugs
`python3 bugs/check_bugs.py` shows 4 FAIL (no model needed). Hints: luck, an index, capital letters, an average. Answers: `solutions/bugs_explained.md`.

## Exercises (answers in solutions/)
- **ex1_pairwise**: judge v1 against v2 twice with the order swapped; count flips.
- **ex2_cost_per_pass**: cost per passing answer, not per request.

## Stretch tasks
- Fix G10 in a "v3" run file so v2's forbidden promise is gone, and get the gate to say "OK to merge".
- Label 10 of v2's replies yourself, pass or fail, and compute your kappa with the judge.
- Send step 5's spans to a local Langfuse (it runs in Docker) instead of a file.
- Add 10 tickets about the UPI outage to the golden set and rerun step 2.

## Talking about it in an interview
"I build a golden set with the customer's experts, run cheap code checks on every change, and use an LLM judge only after checking it against human labels with kappa. I compare versions on the same items with a paired interval, weigh latency and cost with quality, and gate merges on hard rules plus the average. After launch I trace every request, watch drift and feedback, and turn reviewed failures into new test cases." Say "in my practice lab" unless you have shipped it.

## What was and wasn't tested
All steps, both exercises and the bug checks ran end to end on Linux against the stand-in server (`bash tests/run_all_with_mock.sh`). The v1/v2 runs, human labels and judge scores are recorded, made-up data (see `data/_generate.py`), so steps 2 to 4 print the same numbers everywhere. Prices are examples for the arithmetic. Not tested: real Ollama models, macOS.
