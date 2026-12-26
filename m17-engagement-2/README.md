# Lab 17: Running an engagement, part 2 (delivery to handover)

After the statement of work: report progress honestly, record decisions, watch quality after go-live, handle an incident well, keep cost under control, prove the outcome, and hand over so the customer can run it without you.

**Time:** about 2 hours. **Needs:** Python 3.10+ only. Money figures are examples. It continues the lender example from lab 16.

## Run
```bash
cd m17-engagement-2
bash tests/run_all.sh          # or each step below
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Status report | `python3 step1_status.py` | AMBER: ahead of plan (1.06) but a risk scored 16 |
| 2 Decision records | `python3 step2_adr.py` | 4 ADRs written to `adr/`, one superseded, 0 problems |
| 3 Drift | `python3 step3_drift.py` | PSI stable in weeks 1 and 4; week 8 shifted by a new question type; accuracy 83% |
| 4 Incident | `python3 step4_incident.py` | 54 min to detect, 71 to recover, a blameless write-up with owned actions |
| 5 Cost | `python3 step5_cost.py` | forecast ₹82,500 vs ₹70,000 budget; two spike days from retries |
| 6 Outcome | `python3 step6_outcome.py` | accuracy met (lower bound 86.8%), first-reply time missed, GO with conditions |
| 7 Handover | `python3 step7_handover.py` | 6/10 ready, four gaps |

**Checkpoint questions:**
1. Step 1: why decide status by a rule? (So it doesn't stay green until it's suddenly red.)
2. Step 3: what caused the drift? (The business launched top-up loans; the eval set had none.)
3. Step 4: why measure recovery from the start? (Noticing was the slowest part.)
4. Step 6: why is "GO with conditions" honest here? (Accuracy met; the miss is staffing, shown with data.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_status.py`, `b2_psi.py`, `b3_recover.py`, `b4_handover.py`. Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Check post-incident actions for owners, dates and verification (solution: `solutions/ex1_actions.py`).
2. Write a five-line update for the executive sponsor (solution: `solutions/ex2_exec_update.py`).
3. Role-play: ask a friend or any chat assistant to be the customer's CTO in the go/no-go meeting, using step 6's numbers.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11.
