# Lab 10: Choosing models, sizing them, and fine-tuning

You pick a model for a real workload, work out whether it fits in memory, quantize weights by hand, build a fine-tuning dataset properly, then compare last-layer training, LoRA and a full fine-tune on a small numpy model you can read line by line. It ends with distillation and a prompt vs RAG vs fine-tune decision with real arithmetic.

**Why a tiny numpy model?** Fine-tuning an LLM needs a GPU or an Apple silicon Mac and a large download. The ideas (frozen base, low-rank adapter, forgetting, data leakage, quantization error) are the same at 30,000 weights as at 8 billion, and you can watch every number. Exercise 2 gives the commands for a real LoRA run on your Mac.

**Time:** about 2.5 hours. **Needs:** Python 3.10+ and numpy.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m10-model-choice
python3 -m venv .venv && source .venv/bin/activate
pip install numpy
python3 data/_generate.py        # already done; regenerates the same files
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 Choose a model | `python3 step1_choose_model.py` | 3 of 5 candidates fail a hard rule; Mid API at $1,176/month beats the 70B at $7,300 |
| 2 Memory math | `python3 step2_memory_math.py` | 8B KV cache = 128 KiB per token; 16 users at 8k = 16 GiB |
| 3 Quantize | `python3 step3_quantize.py` | int8 changes 0 of 200 answers; int2 with one scale breaks English (0.555) |
| 4 Dataset | `python3 step4_dataset.py` | 3 near-duplicates removed; split by customer; 8 of 200 test tickets overlap; data/ft/*.jsonl written |
| 5 Fine-tune | `python3 step5_finetune.py` | Hinglish 0.435 base, 0.775 LoRA rank 4 (2,304 weights), 0.795 full (33,157) |
| 6 Distil | `python3 step6_distill.py` | student 0.775 on 60 human labels, 0.940 with 300 teacher labels |
| 7 Decide | `python3 step7_decide.py` | fine-tune pays back in 83 days at example prices; the 5-step checklist |

The first run of step 3 trains the base model once (a few seconds) and saves `data/base_model.npz`.

**Checkpoint questions:**
1. Step 1: what would make you pick the self-hosted 70B anyway? (Data must stay in the customer's network, or volume above about 6x.)
2. Step 3: why measure on the Hinglish set, not the English one? (The model is confident on English, so small weight errors don't flip answers; uncertain cases show the damage.)
3. Step 5: last-layer training lost English accuracy (0.925). Why might LoRA on the first layer keep more? (It adds a small change to the features instead of rewriting the decision layer the English answers depend on.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_split.py`: the validation score is too good to be true.
- `b2_kv.py`: the memory estimate is half what the server needs.
- `b3_lora_init.py`: the "untrained" adapter already changes the model.
- `b4_quant.py`: a large weight comes back ten times too small.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Sweep LoRA rank 1 to 16 and two learning rates (solution: `solutions/ex1_rank_sweep.py`).
2. Package a prompt-tuned model with an Ollama Modelfile, then run a real LoRA fine-tune with mlx-lm on your Mac using `data/ft/` (solution and commands: `solutions/ex2_ollama_modelfile.py`). Not tested here.
3. Add 20 Hinglish tickets in your own words (new phrasings) to the training file and rerun step 5. Which helps more: 20 new phrasings or rank 16?

## Interview angles
"When would you fine-tune?" (step 7's checklist). "Will a 70B model fit on our two GPUs?" (step 2). "Why LoRA?" (step 5's weight counts and swappable adapters). "How do you know your fine-tune helped?" (step 4's split and overlap check, then an eval).

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 and numpy (`bash tests/run_all_with_mock.sh`). Not tested: Ollama, mlx-lm, macOS. Prices in steps 1, 6 and 7 are examples, not quotes.
