# Lab 2: How LLMs work, and context engineering

Goes with **Module 2**. About 2 hours. Free and local: Ollama on your own laptop, no API keys.
Each step is a checkpoint: run it, compare with what's described, then move on.

## 0. Setup (skip what you did in Lab 1)

```bash
brew install uv ollama && brew services start ollama
ollama pull qwen2.5:3b
cd m02-llm-internals && uv sync
```

## Step 1: tokens (`step1_tokens.py`)

```bash
uv run python step1_tokens.py
```
**Checkpoint:** a table of characters vs tokens. English and code sit near 3 to 4 characters per token.
The Hindi sentence (same meaning as the English one) uses about 2 to 4 times as many tokens.
**Why it matters:** cost and speed are per token. A support bot for Hindi speakers can cost several times more
than the English one. Exercise 1 turns your numbers into a monthly bill.

## Step 2: next-token prediction (`step2_next_token.py`, no model needed)

**Checkpoint:** the temperature table must match these numbers exactly (it's plain maths):

```
temperature     Friday     Monday   tomorrow     banana
        0.2      0.993      0.007      0.000      0.000
        0.5      0.867      0.117      0.016      0.000
        1.0      0.657      0.242      0.089      0.012
```
Worked check at temperature 1: e^2 = 7.389, e^1 = 2.718, e^0 = 1, e^-2 = 0.135. Sum = 11.242.
Friday = 7.389 / 11.242 = **0.657**.
Then top-p 0.9 drops "banana", and a tiny character-level model writes text at three temperatures:
near-repetitive at 0.3, messier at 2.0.

## Step 3: attention by hand (`step3_attention.py`, no model needed)

**Checkpoint:** a 4 x 4 table. The upper right is all zeros (a token can't look at later tokens).
"bank" spreads its attention over "deposit" and itself, which is how context changes a word's meaning.

## Step 4: latency (`step4_latency.py`)

**Checkpoint:** five lines. Expect: line 1 slower (the model loads into memory, a "cold start");
lines 3 and 4 have a longer time to first token than line 2 (more prompt to read);
line 5 has the longest total (many output tokens). Write down your tokens-per-second number;
on an M1/M2 Mac a 3B model typically writes several tens of tokens per second.

## Step 5: will it fit? (`step5_memory_math.py`, no model needed)

**Checkpoint:** Llama 3.1 8B needs **128 KB of KV cache per token** at 16-bit:
2 (K and V) x 32 layers x 8 KV heads x 128 x 2 bytes = 131,072 bytes. So 32,768 tokens of context = 4 GB,
for ONE conversation, on top of the weights. This is the arithmetic behind every GPU sizing question.

## Step 6: context engineering (`step6_context.py`)

```bash
uv run python step6_context.py a     # silent truncation
uv run python step6_context.py b     # lost in the middle (takes a minute)
uv run python step6_context.py c     # budget assembler, no model needed
```
**Checkpoint a:** with `num_ctx=2048` the model can't find the code (the start of the prompt was cut, with no
error); with 8,192 it answers 4817. Ollama's default context depends on graphics memory: about 4k tokens under 24 GiB, 32k up to 48 GiB, 256k above (docs.ollama.com/context-length).
If an agent "forgets its instructions" on long inputs, check this first.
**Checkpoint b:** a found-count per position. Small models often miss facts in the middle. Your numbers will vary.
**Checkpoint c:** a report of what was kept, trimmed and dropped to fit 2,500 input tokens.

## Step 7: prefix caching (`step7_prefix_cache.py`)

**Checkpoint:** call 1 processes the whole long system prompt; calls 2 and 3 process only a few tokens and are
much faster, because the start of the prompt is unchanged. (Exact counts depend on your Ollama version.)
Cloud APIs sell the same thing as prompt caching, at a discount on cached input tokens.

## Step 8: structured output (`step8_structured.py`)

**Checkpoint:** without a schema, the reply is chatty, maybe with a code fence and "48,250 rupees" as text.
With the schema, it's clean JSON with a number and a currency from the allowed list.

## Fix the bugs (no model needed)

```bash
uv run python bugs/check_bugs.py     # four FAILs to start; fix until four PASS
```
Symptoms are at the top of each file. Explanations: `solutions/bugs_explained.md`.

## Exercises

1. Put your step 1 token counts into `solutions/ex1_cost_by_language.py` and compute the monthly bill for an English vs a Hindi support bot (50,000 chats, 6 turns each, example prices).
2. Run `solutions/ex2_fit_on_my_mac.py`. Which model and context size would you run on an 8 GB Mac? On a 16 GB Mac? Change `RAM_FOR_MODELS_GB`.
3. (No solution) In step 6b, move the instruction "Reply with the number only" to the very start of the prompt. Does the middle position improve?
4. (No solution) Rerun step 4 with `export LLM_MODEL=qwen2.5:7b`. How do time to first token and tokens per second change? Explain it with step 5's numbers.

## Testing note

`tests/run_all_with_mock.sh` runs everything against a stand-in server that imitates Ollama's API with simple
rules. All scripts pass there. I couldn't run Ollama or macOS in my environment, so real numbers are yours to find.
