# Lab 3: RAG agents, from scratch and with LangChain (SupportDesk-RAG)

Goes with **Module 3**. About 3 hours. Free and local (Ollama). You build an IT-support assistant over
10 knowledge-base articles (`data/kb/`), measure it with a 17-question golden set (`data/golden.json`),
then rebuild it with LangChain.

## 0. Setup

```bash
brew install uv ollama && brew services start ollama      # skip if done
ollama pull qwen2.5:3b && ollama pull nomic-embed-text
cd m03-rag && uv sync
```

The whole pipeline is in `rag.py` (about 100 lines). Read it first: load, chunk, embed, search, answer, cite.

## Step 1: chunking (`step1_chunking.py`, no model)

**Checkpoint:** fixed 200-character chunks of `laptop.md` cut sentences in half (look at the endings).
By-section chunks follow the `##` headings and carry the document title, so each chunk makes sense alone.
Overlap of 50 stores about 1.3x the text: that's the price of not losing boundary sentences.

## Step 2: embed and search (`step2_embed_search.py`)

**Checkpoint:** 28 chunks embedded, `index.json` saved, vector length 768 with nomic-embed-text.
For "my vpn says error 809" the top hit should be `vpn#2` (Common errors). Try your own:
`uv run python step2_embed_search.py "laptop got stolen"`.

## Step 3: answer with citations (`step3_answer.py`)

**Checkpoint:** the stolen-laptop answer says the first loss costs nothing and cites `[laptop#1]`.
The parental leave question should get "I don't know based on the IT knowledge base."
"invalid citations: none" means every cited id was really retrieved.
If your model answers the parental-leave question anyway, that's a hallucination: add `min_score`
(exercise 1 shows how to pick it).

## Step 4: measure retrieval (`step4_eval_retrieval.py`)

**Checkpoint:** a table per chunking strategy with Precision@k, Recall@k, hit rate and MRR for k = 1, 3, 5.
- Precision@3 = relevant chunks in the top 3 / 3. One relevant chunk out of 3 = 0.33.
- MRR (mean reciprocal rank) = average of 1 / position of the first relevant hit: first place 1, second place 0.5, third 0.33.
Expect section chunks to be strong at k=1; precision falls as k rises while recall rises. Write down your numbers.

## Step 5: groundedness (`step5_groundedness.py`)

**Checkpoint:** for real answers, no invalid citations and no unknown numbers. For the planted wrong answer
("64 GB, every 2 years"), the number check flags `64` and the judge marks the claim unsupported.
Code checks are free and exact; the judge catches wording the code can't.

## Step 6: rerank (`step6_rerank.py`)

**Checkpoint:** Precision@3 before and after reranking 8 candidates. With a real model, reranking usually helps
on small noisy chunks. Note the cost line: 8 extra model calls per question. That's why production uses a
small reranker model, not a chat model.

## Step 7: multi-turn (`step7_multiturn.py`)

**Checkpoint:** the rewritten question mentions contractors AND the VPN, and its top hit is `vpn#3`.
Without rewriting, "What about contractors?" works only by luck.

## Step 8: LangChain (`step8_langchain.py`)

**Checkpoint:** same answers as `rag.py`. Read the chain line:
`{"context": retriever | format_docs, "question": RunnablePassthrough()} | prompt | llm | StrOutputParser()`.
Each `|` passes the output of one step into the next. In an interview: "I built it from scratch first,
so I know what LangChain's retriever and chain are doing, and where to plug in thresholds and checks."

## Fix the bugs (no model)

```bash
uv run python bugs/check_bugs.py     # 4 FAIL -> fix -> 4 PASS
```
Chunking loses the last piece; search ignores vector length; Precision@k divides by the wrong number;
the citation check trusts ids the model never saw. Explanations in `solutions/bugs_explained.md`.

## Exercises

1. `solutions/ex1_threshold.py`: print top-1 scores for answerable vs unanswerable questions and pick `min_score`.
2. `solutions/ex2_answer_eval.py`: end-to-end score: does the answer contain the expected fact, and does it refuse when it should? Aim for 14+/16 and 1/1.
3. (No solution) Add 5 golden questions of your own, including two that need facts from two different articles. Which metric drops?
4. (No solution) Switch step 4 to `fixed 400/80` chunks and rerun exercise 2. Is end-to-end accuracy better or worse than retrieval metrics suggested?
5. (Stretch) Add hybrid search in Module 4's lab and compare Precision@3 on this same golden set.

## Testing note

`tests/run_all_with_mock.sh` runs everything against a stand-in server (keyword rules and hashed word vectors
instead of real embeddings). All steps pass there. Real numbers on your Mac will differ.
