"""A small simulator of one GPU serving an LLM, so you can see batching, queueing and memory limits without a GPU.
The timing constants are EXAMPLES in the right range for an 8B model on one 24 GB card; measure your own (step 3)."""
import random

STEP_MS, PER_SEQ_MS = 18.0, 0.5           # one decode step: fixed cost + a little per sequence in the batch
PREFILL_MS_PER_TOK = 0.20                 # reading the prompt, per token
KV_TOKENS = 120_000                       # how many tokens of KV cache fit next to the weights (step 2 of lab 10)
MAX_BATCH = 64


def make_requests(rate_per_s, seconds, seed=1, prompt=1200, mean_out=250):
    r = random.Random(seed); t = 0.0; out = []
    while True:
        t += r.expovariate(rate_per_s)
        if t > seconds: return out
        out.append({"arrive": t, "prompt": prompt, "out": max(20, min(800, int(r.expovariate(1 / mean_out))))})


def simulate(reqs, mode="continuous", max_batch=MAX_BATCH, kv_tokens=KV_TOKENS, static_wait_s=0.5):
    """Returns the requests with 'first' (first token time) and 'done' times added."""
    reqs = [dict(q) for q in reqs]
    t, i, waiting, running = 0.0, 0, [], []
    while i < len(reqs) or waiting or running:
        while i < len(reqs) and reqs[i]["arrive"] <= t:
            waiting.append(reqs[i]); i += 1
        if not running and not waiting:
            t = reqs[i]["arrive"]; continue
        admit = []
        if mode == "continuous" or not running:
            if mode == "static" and waiting and len(waiting) < max_batch and i < len(reqs) and t - waiting[0]["arrive"] < static_wait_s:
                t = min(reqs[i]["arrive"], waiting[0]["arrive"] + static_wait_s); continue
            used = sum(q["prompt"] + q["out"] for q in running)
            while waiting and len(running) + len(admit) < max_batch and used + waiting[0]["prompt"] + waiting[0]["out"] <= kv_tokens:
                q = waiting.pop(0); used += q["prompt"] + q["out"]; admit.append(q)
        step = (STEP_MS + PER_SEQ_MS * (len(running) + len(admit))) / 1000
        step += sum(q["prompt"] for q in admit) * PREFILL_MS_PER_TOK / 1000
        t += step
        for q in admit:
            q["first"] = t; q["left"] = q["out"] - 1; running.append(q)
        for q in [q for q in running if q not in admit]:
            q["left"] -= 1
        for q in [q for q in running if q["left"] <= 0]:
            q["done"] = t; running.remove(q)
    return reqs


def pct(xs, p):
    xs = sorted(xs); k = (len(xs) - 1) * p / 100; f = int(k)
    return xs[f] if f + 1 >= len(xs) else xs[f] + (xs[f + 1] - xs[f]) * (k - f)


def summary(done, seconds):
    lat = [q["done"] - q["arrive"] for q in done]; ttft = [q["first"] - q["arrive"] for q in done]
    toks = sum(q["out"] for q in done)
    end = max(q["done"] for q in done)
    return {"n": len(done), "tok_s": toks / end, "p50": pct(lat, 50), "p95": pct(lat, 95), "ttft50": pct(ttft, 50), "ttft95": pct(ttft, 95)}
