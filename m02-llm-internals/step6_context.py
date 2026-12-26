"""Step 6: context engineering.
  a) Ollama silently cuts long prompts at its context size (num_ctx). See it happen.
  b) A small 'lost in the middle' test: does the model find a fact at the start, middle and end?
  c) A token-budget assembler: decide what goes into the window, in what order.
"""
import random, sys
from common.llm import ollama_chat, ask

FILL = ("Log entry: the nightly batch completed normally and no alerts were raised by the monitoring system. ")


def needle_prompt(position, n_fill=180):
    lines = [FILL] * n_fill
    fact = "IMPORTANT: the vault code is 4817. "
    at = {"start": 0, "middle": n_fill // 2, "end": n_fill}[position]
    lines.insert(at, fact)
    return "".join(lines) + "\nQuestion: what is the vault code? Reply with the number only."


def part_a():
    p = needle_prompt("start")
    for ctx in [2048, 8192]:
        r = ollama_chat([{"role": "user", "content": p}], options={"num_ctx": ctx, "temperature": 0})
        print(f"num_ctx={ctx:5d}  prompt tokens processed: {r.get('prompt_eval_count')}  answer: {r['message']['content'].strip()[:40]!r}")
    print("With 2,048 the start of the prompt (where the fact is) was cut off without any error. That's a classic production bug.")


def part_b(trials=3):
    for pos in ["start", "middle", "end"]:
        ok = 0
        for _ in range(trials):
            r = ollama_chat([{"role": "user", "content": needle_prompt(pos)}], options={"num_ctx": 8192, "temperature": 0.7})
            ok += "4817" in r["message"]["content"]
        print(f"fact at the {pos:6s}: found {ok}/{trials}")
    print("Small models often do worst in the middle. Put critical instructions and facts at the start or the end.")


def assemble(parts, budget, count=lambda s: len(s) // 4):
    """parts: list of (name, text, priority, can_trim). Lower priority number = more important.
    Keeps the most important parts whole; trims trimmable ones; drops the rest. Returns (prompt, report)."""
    used, keep, report = 0, {}, []
    for name, text, pri, can_trim in sorted(parts, key=lambda p: p[2]):
        t = count(text)
        if used + t <= budget:
            keep[name] = text; used += t; report.append(f"  kept    {name:12s} {t:5d} tokens")
        elif can_trim and budget - used > 50:
            room = (budget - used) * 4
            keep[name] = text[:room] + " [trimmed]"; used = budget; report.append(f"  trimmed {name:12s} {t:5d} -> {room//4} tokens")
        else:
            report.append(f"  dropped {name:12s} {t:5d} tokens")
    order = [p[0] for p in parts]                      # original reading order, not priority order
    prompt = "\n\n".join(keep[n] for n in order if n in keep)
    return prompt, report, used


def part_c():
    parts = [("instructions", "You are a support assistant. Answer only from the documents. If unsure, say so. " * 3, 0, False),
             ("tools", "Tool: create_ticket(summary, priority). " * 20, 1, False),
             ("examples", "Example Q/A pair. " * 60, 4, False),
             ("history", "User and assistant turns from earlier. " * 150, 3, True),
             ("documents", "Retrieved policy text about refunds and returns. " * 300, 2, True),
             ("question", "Customer: can I return a laptop after 20 days?", 0, False)]
    budget = 3000 - 500        # window 3,000, keep 500 free for the answer
    prompt, report, used = assemble(parts, budget)
    print(f"Window 3,000 tokens, 500 reserved for the answer, so {budget} for input:")
    print("\n".join(report)); print(f"  total used: {used} tokens")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("a", "all"): print("== a) silent truncation =="); part_a()
    if which in ("b", "all"): print("\n== b) lost in the middle =="); part_b()
    if which in ("c", "all"): print("\n== c) budget assembler =="); part_c()
