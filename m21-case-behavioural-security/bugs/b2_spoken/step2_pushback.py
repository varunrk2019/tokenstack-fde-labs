"""Step 2: customer pushback. Write your reply for each line in my/pushback.md (one '## id' heading per reply), then run
  python3 step2_pushback.py my/pushback.md
It checks four moves in each reply: acknowledge, give a number, offer an alternative, end with a question.
It checks the moves are there, not that your reply is good. Read the model answer after."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BANK = {b["id"]: b for b in json.load(open(os.path.join(HERE, "data", "pushback.json")))}


def parse(text):
    parts = re.split(r"^##\s+(\S+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def moves(reply, bank_item):
    r = reply.lower()
    return {m: any(k in r for k in ks) for m, ks in bank_item["moves"].items()}


def spoken_seconds(text, wpm=100):
    return round(len(text.split()) / wpm * 60)


if __name__ == "__main__":
    mine = parse(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "my", "pushback.md")).read())
    total = 0
    for pid, b in BANK.items():
        rep = mine.get(pid, "")
        got = moves(rep, b) if rep else {m: False for m in b["moves"]}; total += sum(got.values())
        print(f"{pid:11} {sum(got.values())}/4  " + "  ".join(f"{m}:{'yes' if v else 'NO'}" for m, v in got.items()) + f"  ~{spoken_seconds(rep)} s spoken")
        print(f"   customer: {b['customer']}\n   model:    {b['model']}\n")
    print(f"moves found: {total}/{4 * len(BANK)}")
