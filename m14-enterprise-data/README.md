# Lab 14: Enterprise data and integration

Real customer data is messy, scattered and guarded. You clean an old billing export, let people query a database in plain words safely, wrap a mainframe file and a SOAP service as tools, keep an index fresh with change data capture, match customers across systems, carry permissions into search, and enforce a data contract.

**Time:** about 2.5 hours. **Needs:** Python 3.10+, `openai`, `pydantic`. Step 2 calls a model (Ollama or the stand-in); everything else is plain Python.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m14-enterprise-data
python3 -m venv .venv && source .venv/bin/activate
pip install openai httpx pydantic
python3 data/_generate.py          # already done; rebuilds shop.db and the messy files
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Messy files | `python3 step1_messy_files.py` | 5 clean rows, 4 quarantined with reasons; '1,23,456.00' read as 123456.0 |
| 2 Text to SQL | `python3 step2_text_to_sql.py` | 5 of 6 right; the DELETE blocked; 'Bangalore' returning NULL |
| 2b Table guard | `python3 step2b_table_guard.py` | six queries for a hidden salaries table pass the text check; the database refuses all six |
| 3 Legacy systems | `python3 step3_legacy.py` | a fixed-width mainframe line and a SOAP reply turned into clean JSON |
| 4 CDC | `python3 step4_cdc.py` | 612 re-embeddings instead of 120,000; the deleted document gone |
| 5 Entity matching | `python3 step5_entity_match.py` | right, wrong and missed matches at 3 thresholds; Gupta vs Gupte |
| 6 Permissions | `python3 step6_acl_sync.py` | a user still seeing a document until permissions sync |
| 7 Data contract | `python3 step7_contract.py` | 4 rows quarantined, the batch refused at 67% failures |

With a real model in step 2, results vary; run it 3 times and note which questions are stable.

**Checkpoint questions:**
1. Step 1: what do you ask the customer before loading anything? (Date format, currency rules, what negatives mean, who owns fixes.)
2. Step 2: three layers stop a DELETE. Which one still works if the other two have a bug? (The read-only connection.) And if a query names a table you meant to hide? (Only the rights of the database user stop it; see step 2b.)
3. Step 6: why filter before ranking, not after? (Filtering after can leave too few results, or none; and the model must never see a forbidden document.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_date.py`: November becomes March.
- `b2_amount.py`: a lakh-formatted amount won't parse.
- `b3_watermark.py`: a row slips past the sync.
- `b4_sqlguard.py`: a DELETE rides along with a SELECT.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Repair empty results by mapping synonyms and retrying (solution: `solutions/ex1_sql_retry.py`).
2. Merge one customer from three systems with a system-of-record table and log conflicts (solution: `solutions/ex2_conflicts.py`).
3. Read a real PDF invoice with `pypdf` and push its fields through step 7's contract. Not tested here.
4. Replace step 4's timestamp scan with Debezium on a local Postgres in Docker. Not tested here.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 against the stand-in (`bash tests/run_all_with_mock.sh`). Not tested: a real model, macOS, pypdf on real invoices, Debezium.
