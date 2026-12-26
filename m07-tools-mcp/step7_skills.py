"""Step 7. Skills: folders of instructions (and scripts) that an agent loads only when a task needs them.
Only each skill's name and one-line description sit in the prompt; the full text is read on demand."""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def load_skills():
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, "skills", "*", "SKILL.md"))):
        text = open(p).read()
        meta = dict(re.findall(r"^(\w+): (.+)$", text.split("---")[1], re.M))
        out.append({"name": meta["name"], "description": meta["description"], "body": text.split("---", 2)[2].strip(), "path": p})
    return out


def ntok(s):
    return round(len(s) / 4)             # rough: about 4 characters per token in English


skills = load_skills()
index = "\n".join(f"- {s['name']}: {s['description']}" for s in skills)
print("What sits in the prompt all the time (the index):\n" + index)
print(f"\n   index = about {ntok(index)} tokens; all full skill bodies = about {sum(ntok(s['body']) for s in skills)} tokens")

task = "Customer says ORD-1002 arrived cracked, what do we do?"
words = set(re.findall(r"[a-z]+", task.lower()))
pick = max(skills, key=lambda s: len(words & set(re.findall(r"[a-z]+", s["description"].lower()))))
print(f"\nTask: {task}\nChosen skill: {pick['name']} (a real agent lets the model choose from the index)")
print(f"Loaded now: about {ntok(pick['body'])} tokens of instructions:\n")
print(pick["body"][:600])
print("\nWith 20 skills of about 2,000 tokens each, loading all would cost 40,000 tokens per request.")
print("Names and descriptions at about 30 tokens each cost 20 x 30 = 600. That is the point of loading on demand.")
