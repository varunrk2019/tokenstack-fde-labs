# Lab 16: Running an engagement, part 1 (discovery to statement of work)

Before any code: find out what the customer really needs, prove it's worth doing, pick a pilot that's safe to get wrong, agree how success is measured, estimate honestly, price it, and write it down so nobody argues later. These are the parts of the FDE job that interviews probe in the case and customer rounds.

**Time:** about 2 hours. **Needs:** Python 3.10+ only. All money figures are examples for the arithmetic, not quotes.

The running example is a lender (made up) whose support agents answer loan-status emails by looking in three systems.

## Run
```bash
cd m16-engagement-1
bash tests/run_all.sh          # or each step below
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Discovery | `python3 step1_discovery.py` | 8 of 14 items known, 3 vague, 3 missing, with the next question for each; coverage 68% |
| 2 Value case | `python3 step2_value.py` | today ₹10,80,000 a month; payback 8.0 months expected, 17.2 worse, never in the bad case |
| 3 Choose the pilot | `python3 step3_prioritise.py` | "draft replies for agents" wins; auto-approving loans waits |
| 4 Success metrics | `python3 step4_metrics.py` | 196 questions for ±5%; 184/200 can't prove "at least 90%" |
| 5 Estimate | `python3 step5_estimate.py` | 44 likely days vs 52 at 80% confidence: about 10 weeks |
| 6 Pricing | `python3 step6_pricing.py` | ₹5.36 per conversation; break-even ₹17.86 at this volume |
| 7 Statement of work | `python3 step7_sow.py` | 8 problems in the first draft, 0 after fixing, and the full document |

**Checkpoint questions:**
1. Step 1: which missing item would you chase first, and why? (Data access: it takes weeks and blocks everything.)
2. Step 2: why show a bad case? (The CFO will ask, and it tells you whether to start smaller.)
3. Step 4: why agree the test set before building? (So nobody, you included, moves the goalposts.)
4. Step 5: which tasks drive the spread? (Access and the security review: neither is engineering.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_payback.py`: payback looks too good.
- `b2_pert.py`: the estimate formula is wrong.
- `b3_sample.py`: too few test questions.
- `b4_lint.py`: an unmeasurable acceptance criterion slips through.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. The customer asks for WhatsApp in week 6. Work out dates and price and write the change request (solution: `solutions/ex1_change_request.py`).
2. A scored RAID log (risks, assumptions, issues, dependencies) with late items flagged (solution: `solutions/ex2_raid_log.py`).
3. Role-play: ask a friend or any chat assistant to play this lender's support head in a 20-minute discovery call, then score your notes with step 1.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11. Nothing here needs a Mac-specific tool.
