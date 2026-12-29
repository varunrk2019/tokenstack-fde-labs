# Lab 20: FDE coding rounds (about 2 hours 20 minutes, or one problem a day)

FDE coding rounds test practical work more than puzzles. You build a small working piece, extend code that someone else wrote, find bugs, and check code an AI assistant wrote. This lab gives you six timed problems, each with tests, so you can score yourself.

## Set up (once; Mac commands)
```bash
cd m20-coding-rounds
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## How to practise
1. Pick a problem. Start a timer for its budget below.
2. Say your plan out loud for one minute before you type, as you would in the interview.
3. Edit only the file named in the problem. Run its tests as you go.
4. When the timer ends, stop and score yourself: `python3 run_round.py`
5. Then read the reference solution in `solutions/` and compare.

| Problem | Budget | What it tests |
|---|---|---|
| p1_rate_limit | 20 min | A token bucket per customer: state, time, edge cases |
| p2_api | 30 min | FastAPI: cursor pagination and idempotent POST with an Idempotency-Key header, also when two retries arrive at the same moment |
| p3_sql | 25 min | Joins, GROUP BY, ROW_NUMBER, running totals (also when two orders share a date), NOT IN |
| p4_extend | 25 min | Add GST per line (0, 5, 18, 40%, India's rates since Sept 2025) without breaking old behaviour |
| p5_debug | 20 min | Three planted bugs in a log parser (string slicing, p95 rank, an off-by-one comparison) |
| p6_review | 20 min | AI-written batching code that drops the last batch and makes empty ones |

`python3 run_round.py --solutions` runs the tests against the reference solutions. It should print 26/26. That proves the tests themselves are right.

## What interviewers look for (from published candidate reports; not any company's official rubric)
- You ask one or two questions about the spec before coding (for p1: is time in seconds? per customer or global?).
- You get a simple version working first, then handle edge cases.
- You write or run tests without being told.
- In p6, you read AI-written code line by line and say what you checked. Interviewers in 2026 often allow an AI assistant and then grade whether you caught its mistakes.
- You say the time and space cost of your solution in one sentence.

## Worked numbers you should be able to say
- p1: capacity 5, rate 1 per second. Five requests at t=0 pass, the sixth fails. At t=1.0 one token is back, so one more passes.
- p4: 2 x 1,000 = 2,000 at 18% GST = 360. 500 less 10% = 450 at 5% = 22.50. 3 x 100 = 300 at 0% = 0. GST = 382.50, total = 3,132.50.
- p5: nearest-rank p95 of 20 values is the ceil(0.95 x 20) = 19th value.
