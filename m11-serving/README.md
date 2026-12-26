# Lab 11: Private model serving, capacity and reliability

Customers who can't send data to a public API ask the same questions: will it be fast enough, how many GPUs, what happens when it breaks, and can you install it with no internet? This lab answers each with a measurement or a calculation.

**Time:** about 2.5 hours. **Needs:** Python 3.10+, `openai`. Steps 1 and 3 call a real endpoint: Ollama on your laptop, or the course stand-in. Steps 2, 4 to 7 run a small GPU simulator (`gpusim.py`) because a laptop can't show a 24 GB server card under load; its timing constants are examples.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m11-serving
python3 -m venv .venv && source .venv/bin/activate
pip install openai httpx
ollama serve &                  # or: python3 tests/mock_llm_server.py 8765 & ; export LLM_BASE_URL=http://localhost:8765/v1
ollama pull qwen2.5:3b
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Stream timing | `python3 step1_stream_timing.py` | TTFT, chunks per second and total time for 3 runs (first run slower: model loading) |
| 2 Batching | `python3 step2_batching.py` | continuous batching keeps TTFT p95 at 1.0 s up to 2 req/s; static batching is already at 17 s at 0.5 req/s |
| 3 Load test | `python3 step3_load_test.py` | latency rises with users while requests per second levels off |
| 4 Capacity | `python3 step4_capacity.py` | peak 0.69 req/s; one GPU good to 2.0 req/s; plan 2 GPUs |
| 5 SLOs | `python3 step5_slo.py` | 216 minutes of error budget at 99.5%; 60% used; latency SLO missed (5.6% over 4 s) |
| 6 Fallback | `python3 step6_fallback.py` | 633 failures with no protection, 580 with retries, 1 with breaker plus fallback |
| 7 Air-gapped | `python3 step7_airgap.py` | the manifest catches one changed byte |

On Ollama, try step 3 twice: once as is, once after restarting with `OLLAMA_NUM_PARALLEL=4 ollama serve`.

**Checkpoint questions:**
1. Step 2: why does throughput stop at about 550 tokens/s even though a batch of 64 could do more? (Each new prompt's prefill pauses everyone's decoding; exercise 1 explores it.)
2. Step 4: why plan at 70%, and why the extra GPU? (Latency rises sharply near the knee; one card must be able to fail or be patched.)
3. Step 6: why did retries make p95 worse? (Each retry waited for a full 10 s timeout during the outage.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_littles.py`: 12,000 requests in flight.
- `b2_retry.py`: bad requests are retried.
- `b3_breaker.py`: the backend is never tried again.
- `b4_verify.py`: a changed file passes the check.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Sweep KV memory and batch limit to see what buys capacity (solution: `solutions/ex1_memory_vs_capacity.py`).
2. Run burn-rate alerts hour by hour over a month (solution: `solutions/ex2_burn_alert.py`).
3. On a Linux machine with an NVIDIA GPU, run `vllm serve Qwen/Qwen2.5-3B-Instruct` and point step 1 and step 3 at `http://localhost:8000/v1`. Not tested here (no GPU).
4. Add per-customer rate limits (lab 9 step 6) in front of the simulator and show one noisy customer no longer slows the others.

## Words to know
TTFT (time to first token), prefill (reading the prompt), decode (writing one token per step), KV cache (stored attention keys and values for each token so far), continuous batching, SLO (service level objective: the target), SLA (the contract, with penalties), error budget, burn rate, circuit breaker, air-gapped (no network path to the internet).

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 against the stand-in (`bash tests/run_all_with_mock.sh`). Not tested: Ollama, vLLM, a real GPU, macOS.
