"""Exercise 2 solution: package a prompt-tuned model with Ollama (no training), and the commands for a real LoRA run on a Mac.
This writes files and prints commands; it doesn't run Ollama or mlx-lm (not tested here)."""
import os
import _path  # noqa: F401

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mf = os.path.join(here, "data", "Modelfile")
open(mf, "w").write('''FROM llama3.2:3b
PARAMETER temperature 0
PARAMETER num_ctx 4096
SYSTEM """Classify the support ticket as one of: late, damaged, refund, payment, account. Reply with the label only.
Tickets may be in Hindi-English mix. Examples: "parcel abhi tak nahi aaya" -> late. "do baar paise kate" -> payment."""
''')
print("Wrote data/Modelfile. On your Mac:")
print("   ollama create shopkart-triage -f data/Modelfile")
print('   ollama run shopkart-triage "saman tuta hua aaya"\n')
print("A real LoRA fine-tune on Apple silicon with mlx-lm (downloads under 1 GB; not tested here):")
print("   pip install mlx-lm")
print("   mlx_lm.lora --model mlx-community/Llama-3.2-1B-Instruct-4bit --train --data data/ft --iters 200 --batch-size 4")
print('   mlx_lm.generate --model mlx-community/Llama-3.2-1B-Instruct-4bit --adapter-path adapters --prompt "OTP nahi aa raha"')
print("\nThen score both against data/hinglish_test.jsonl with the same eval, and keep whichever wins. Report the")
print("overlap from step 4 next to the score.")
