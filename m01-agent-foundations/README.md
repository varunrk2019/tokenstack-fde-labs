# Lab 1: Agent foundations (ReAct from scratch, 4 patterns, memory, CRM lead qualifier)

Goes with **Module 1** of the FDE prep course. About 2 to 3 hours.
Everything runs on your own laptop with a free local model. No API keys, no cost.

## 0. One-time setup (about 15 minutes)

```bash
# Homebrew, if you don't have it: https://brew.sh
brew install uv ollama
brew services start ollama          # keeps the model server running in the background
ollama pull qwen2.5:3b              # the chat model, about 1.9 GB
ollama pull nomic-embed-text        # the embedding model, about 270 MB
ollama run qwen2.5:3b "Say hi in five words"   # quick check, should reply
```

Then, in this folder:

```bash
uv sync          # creates .venv and installs the one dependency (openai)
```

Every command below starts with `uv run`, which uses that environment.

**Which model?** `qwen2.5:3b` works on an 8 GB Mac and supports tool calling. With 16 GB or more,
try `export LLM_MODEL=qwen2.5:7b` for noticeably better reasoning. Run the same step on both and
compare: that comparison is a real FDE skill (picking the smallest model that does the job).

**Using a paid API instead (optional):** any OpenAI-compatible endpoint works, for example
`export LLM_BASE_URL=https://api.openai.com/v1 LLM_API_KEY=sk-... LLM_MODEL=gpt-4o-mini EMBED_MODEL=text-embedding-3-small`.
The whole lab costs a few cents on a small model. Not needed.

## How to read the outputs below

The tool results (numbers from `company_lookup` and `calculator`) are exact and will match.
The model's own words will differ on your machine and between runs. That's normal.

---

## Step 1: one model call (`step1_first_call.py`)

```bash
uv run python step1_first_call.py
```

What you'll see and what it teaches:
- **A.** A one-sentence answer, then a line like `[1 model calls, 30 prompt tokens + 25 output tokens, 0.9s]`.
  Tokens are the pieces of text the model reads and writes. You pay (or wait) per token.
- **B.** Temperature 0: the same name three times, or nearly. Temperature is how much randomness the model adds.
- **C.** Temperature 1.0: usually three different names.
- **D.** The model says hello, then does NOT know your name in the next call. Models have no memory.
  Memory is only what you send.

## Step 2: a ReAct agent with no framework (`step2_react_from_scratch.py`)

```bash
uv run python step2_react_from_scratch.py
```

Expected shape:

```
--- step 1 (model) ---
Thought: I need Northwind's revenue and employee count.
Action: company_lookup
Action Input: {"name": "Northwind Logistics"}
--- step 1 (tool) ---
Observation: {"company": "Northwind Logistics", ..., "employees": 800, "revenue_cr": 120, ...}
--- step 2 (model) ---
Action: calculator
Action Input: {"expression": "120 * 100 / 800"}
--- step 2 (tool) ---
Observation: 15.0
...
ANSWER: about 15 lakh rupees per employee
```

The arithmetic: 120 crore = 120 x 100 = 12,000 lakh. 12,000 lakh / 800 employees = **15 lakh per employee**.

Read the code. The whole agent is: call the model, stop at `Observation:`, parse the action, run the tool,
paste the result back, repeat, and give up after `MAX_STEPS = 6`.

Try a question that makes it fail, and watch the error go back to the model as an observation:
```bash
uv run python step2_react_from_scratch.py "What is the revenue per employee of Northwind Logistic?"
```
(misspelled: the tool replies "Did you mean: Northwind Logistics?", and the model usually retries.)

## Step 3: native tool calling (`step3_tool_calling.py`)

```bash
uv run python step3_tool_calling.py
```

Expected tool calls (the order can vary):

```
step 1: company_lookup({'name': 'Acme Robotics'}) -> {... "employees": 2600, ..., "offices": 6}
step 2: company_lookup({'name': 'Orbit Fintech'}) -> {... "employees": 1400, ..., "offices": 3}
step 3: calculator({'expression': '2600 / 6 - 1400 / 3'}) -> -33.333333
ANSWER: Orbit Fintech has more employees per office, by about 33.
```

The arithmetic: Acme 2,600 / 6 = 433.3. Orbit 1,400 / 3 = 466.7. Difference 466.7 - 433.3 = **33.3**.
A small model sometimes skips the calculator and does it in its head. Count how often, out of 5 runs.
That number is your first eval.

## Step 4: the patterns (`step4_patterns.py`)

```bash
uv run python step4_patterns.py routing
uv run python step4_patterns.py reflection
uv run python step4_patterns.py planning
```

- **routing:** three tickets go by keyword rules (`rules -> billing`), only the thank-you note needs the model.
  Rules first, model for the leftovers.
- **reflection:** draft, check, rewrite. Code checks word count and the company name; a critic prompt checks tone.
  Watch the word count fall between rounds. It stops after 3 rounds at most.
- **planning:** the model writes a JSON plan (two lookups), code runs it, and code does the division:
  Acme 950 crore x 100 / 2,600 = **36.54 lakh** per employee. Granite 3,100 x 100 / 5,200 = **59.62 lakh**. Granite is higher.

## Step 5: memory (`step5_memory.py`)

```bash
uv run python step5_memory.py
uv run python step5_memory.py "Which account needs a security review?"
```

You'll see five notes with a similarity score each (0 to 1; higher means closer in meaning).
With `nomic-embed-text`, the Tuesday-calls note should rank first for the first question.
Then the trimming demo: 9 messages become 4 when the history is over budget.

---

## The project: CRM Lead Qualifier (`project/`)

10 inbound leads (`data/leads.csv`). For each: is it worth a sales rep's time, and which rep?

```bash
uv run python -m project.qualify      # decides, prints the reason trail, writes project/decisions.jsonl
uv run python -m project.eval         # compares with data/labels.csv
```

The design (this is what you defend in an interview):
1. **Code** removes duplicates (L10 is the same person as L01), looks up company size, sets segment and region.
2. **The model** does one job: read the free-text message and return JSON with intent, urgency and budget.
   The JSON is checked; bad output becomes `needs_human`, never a guess.
3. **Code** scores with a fixed rubric (intent 40 or 10, urgency 20/10/0, budget 15, seniority 20/10/0, segment 10, free email -10)
   and routes: threshold 60, existing open opportunities stay with their owner.

Worked score for L01: buying 40 + high urgency 20 + budget 15 + VP 20 + mid-market 10 = **105**, above 60, so qualified, routed to the India mid-market rep.

Target: 9 or 10 out of 10 on both lines of `project.eval`. If a lead is wrong, the trail shows whether
the model misread the message or the rubric is off. That split is the whole point of the design.

Then run the free-roaming version, where the model makes every decision:

```bash
uv run python -m project.agent_mode --runs 3
```

Count the `CHANGED` lines and the routes that aren't real reps. Compare with `qualify.py`, which gives
the same answer every time and explains itself. In an interview: "Many people would call it an agent. I'd
build it as a workflow with one model step, because the path is known and sales managers need to
audit every decision."

---

## Fix the bugs (practice for the debugging round)

`bugs/` holds four small files, each with a real-world symptom at the top and one bug inside.
No model needed:

```bash
uv run python bugs/check_bugs.py
```

**Checkpoint:** at first all four say `FAIL`. Fix each file until all four say `PASS`.
Time yourself: aim for under 20 minutes for all four. Read the symptom, form a guess, prove it with a
print or a tiny test, then fix. Explanations are in `solutions/bugs_explained.md`.

## Exercises (solutions in `solutions/`)

1. Add a `days_until(date)` tool to the step 3 agent and ask how many days are left until Acme's renewal on 2027-03-01. (`ex1_new_tool.py`)
2. Real agents loop: they call the same tool with the same input again and again. Add a guard that blocks a repeated call. (`ex2_loop_guard.py`)
3. Move the qualifier's threshold from 30 to 100 and print precision and recall at each step. Which threshold would you pick if reps are expensive? If missing a big deal is worse? (`ex3_threshold_sweep.py`, no model calls)
4. Give the agent a token budget of 3,000 tokens per question and stop cleanly when it's spent. (`ex4_token_budget.py`)
5. (No solution.) Switch to `qwen2.5:7b`, rerun `project.qualify` and `project.eval`, and write down accuracy, total tokens and seconds for both models. Which would you ship, and why?

Run a solution with `uv run python solutions/ex1_new_tool.py`.

## Testing without a model

`tests/run_all_with_mock.sh` runs every script against a stand-in server that answers by keyword rules.
It proves the code runs. It says nothing about model quality. I used it to test this lab; I couldn't run
Ollama or macOS in my environment, so the steps above with a real model are yours to try first.

## Interview lines this lab gives you

- "An agent is a model in a loop: it picks a tool, sees the result, and decides again, with a step limit."
- "I put deterministic logic in code and use the model only for the fuzzy part, then validate its output."
- "I measure: precision and recall on a labelled set, tokens and latency per run."
