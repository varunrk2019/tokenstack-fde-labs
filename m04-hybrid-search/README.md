# Lab 4: Hybrid search (keyword + meaning), with Qdrant

**What you build.** The lab 3 IT help desk, now searched two ways at once: BM25 keyword search written by hand, and embedding search, fused with reciprocal rank fusion (RRF). Then the same thing inside Qdrant, with a permission filter.

**Why an FDE needs it.** Customer data is full of exact strings: error codes, part numbers, policy IDs, ticket numbers. Embeddings blur those ("SC-2210" and "SC-2201" look alike). Users also ask in their own words, which keyword search misses. Almost every enterprise RAG system ships hybrid search, and interviewers ask why.

**Time.** About 2 hours, plus stretch tasks.

## Words used here
- **BM25**: a keyword score. A word counts more when it is rare across chunks (IDF) and when it appears in the chunk, with diminishing returns for repeats (TF saturation), and long chunks are penalised a little (length normalisation).
- **Sparse vector**: a list of (word id, weight) pairs for the few words a chunk contains. BM25 can be stored this way.
- **Dense vector**: the embedding, hundreds of numbers, almost none zero.
- **RRF**: reciprocal rank fusion. Each list votes 1/(k + rank) for each chunk; add the votes.
- **hit@3, MRR**: from lab 3. Share of questions with a right chunk in the top 3; average of 1/rank of the first right chunk.
- **Pre-filter**: apply a rule (like "contractors see only audience=all") inside the search, before ranking.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m04-hybrid-search
uv venv && source .venv/bin/activate     # or: python3 -m venv .venv
uv pip install -e .                      # openai, httpx, numpy, qdrant-client
ollama serve                             # in another terminal, if not running
ollama pull qwen2.5:3b && ollama pull nomic-embed-text
```
No database server is needed: Qdrant runs inside Python ("local mode"). Optional, to try a real server:
```bash
docker run -p 6333:6333 qdrant/qdrant
export QDRANT_URL=http://localhost:6333
```

## Steps and checkpoints
Run each with `python3 stepN_....py`.

1. **step1_why_hybrid**: dense and BM25 top 3 for four questions.
   Checkpoint: on SC-2210 and SC-2201, BM25 puts the right error-codes chunk first. On "money for setting up a desk at my house", BM25 finds nothing useful. Write down where dense went wrong.
2. **step2_bm25**: IDF, TF saturation and one weight worked out by hand.
   Checkpoint: do the weight for "sc-2210" in error-codes#3 on paper, from the printed tf, length and average length. You should get about 4.11.
3. **step3_fusion**: RRF by hand, then a weighted mix.
   Checkpoint: explain why a chunk that is 1st in one list and missing from the other can lose to a chunk that is 2nd in both. (1/61 = 0.0164 versus 2/62 = 0.0323.)
4. **step4_eval**: hit@3 and MRR per question type for dense, BM25, RRF and weighted, plus an alpha sweep.
   Checkpoint: which method wins on "exact", which on "paraphrase", and does RRF match or beat the best single method on "all"? With only 4 paraphrase questions, one question moves hit@3 by 0.25, so say how sure you are.
5. **step5_qdrant**: the same search in Qdrant: two named vectors per point, two prefetches, RRF fusion.
   Checkpoint: "Check 1" difference about 0, and "Same order: True". If not, your sparse vectors or rank counting differ from the hand version. "Check 3": Qdrant's default constant (k = 2, counting from 0) and k = 60 can pick different winners. Say which one you would use and how you would check.
6. **step6_filters**: a contractor's question with staff-only documents in the way.
   Checkpoint: post-filtering leaves fewer than 4 results; pre-filtering returns 4, none of which answer the question. Say what the assistant should reply.

## Find the bugs
`python3 bugs/check_bugs.py` shows 4 FAIL. Fix each file in `bugs/` until all PASS. Hints: negative weights, scales, a fraction upside down, order of operations. Answers in `solutions/bugs_explained.md`.

## Exercises (answers in solutions/)
- **ex1_tune**: tune the RRF constant and candidate pool on half the questions, test on the other half.
- **ex2_code_boost**: send questions that contain an error code to a BM25-heavy mix, the rest to RRF.

## Stretch tasks
- Add 5 questions of your own that dense gets wrong and hybrid gets right. Then 2 where hybrid makes it worse. Explain both.
- Add a reranker after fusion (lab 3 step 6) and measure MRR again. Where does it help most?
- Replace the hand-written sparse vectors with Qdrant's IDF modifier: store term counts with `SparseVectorParams(modifier=models.Modifier.IDF)` and compare rankings. Note what changes and why (Qdrant then does the IDF part; you still do TF and length).
- Add a `team` filter and a date filter ("only documents updated after 2025") and check it works on both sides of the fusion.
- Run against the Docker server with `QDRANT_URL` and time 1,000 queries both ways.

## Talking about it in an interview
"I'd start with hybrid search when the data has codes or IDs. BM25 catches exact tokens, embeddings catch paraphrases, and RRF fuses them without tuning because it uses ranks, not scores. Then I'd measure on a golden set split by question type, and only tune weights if the split shows a clear gap. Permissions go in the query as a pre-filter, never after ranking." Say "in my practice lab" unless you have shipped it.

## What was and wasn't tested
Every step, both exercises and the bug checks were run end to end on Linux against the stand-in server in `tests/` (`bash tests/run_all_with_mock.sh`). The stand-in's embeddings are hashed words, so dense search there behaves like keyword search and the step 4 numbers mean nothing. Qdrant was tested in local mode only, not the Docker server. Not tested: real Ollama models, macOS.
