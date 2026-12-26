"""Step 7. Prompting, RAG or fine-tuning? Most problems are solved by the first two. A worked break-even and a checklist."""
DAY = 20_000
PRICE_IN = 0.80 / 1e6                     # EXAMPLE $ per input token (mid API model from step 1)
FEW_SHOT_TOKENS = 900                     # 12 worked examples pasted into every prompt
FT_ONE_OFF = 400.0                        # EXAMPLE: data labelling time + training run + eval, in $
FT_PRICE_IN = 1.20 / 1e6                  # EXAMPLE: fine-tuned models often cost more per token to serve

base_prompt = 1_200
few = DAY * (base_prompt + FEW_SHOT_TOKENS) * PRICE_IN
ft = DAY * base_prompt * FT_PRICE_IN
print("Option A, few-shot prompt  :", f"{DAY:,} x ({base_prompt} + {FEW_SHOT_TOKENS}) x $0.80/M = ${few:,.2f}/day")
print("Option B, fine-tuned model :", f"{DAY:,} x {base_prompt} x $1.20/M = ${ft:,.2f}/day, plus ${FT_ONE_OFF:.0f} once")
if ft < few:
    print(f"Saving ${few - ft:,.2f}/day, so the one-off cost pays back in {FT_ONE_OFF / (few - ft):.0f} days.")
else:
    print("Fine-tuning costs more per day here, so it only makes sense for quality, latency or data-location reasons.")
print("""
Checklist, in order:
 1. Prompt better: clear instructions, examples, output format. Measure with an eval (lab 8).
 2. Missing knowledge, or knowledge that changes (policies, prices, orders)? Use RAG or tools, not fine-tuning.
 3. Still failing on style, format, a narrow task, or a language mix? Fine-tune (LoRA) on a few hundred to a few
    thousand good examples, and keep the eval to prove it helped.
 4. Too slow or costly at volume? Distil into a smaller model, or quantize (steps 3 and 6).
 5. Data can't leave the customer? Open model, self-hosted (step 2 sizes it; lab 11 serves it).""")
