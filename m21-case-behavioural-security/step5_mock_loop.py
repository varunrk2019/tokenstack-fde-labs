"""Step 5: a 60-minute mock loop on your own. Picks one case, one pushback, two story prompts and one security
question, with times. Use a timer and record yourself if you can.  python3 step5_mock_loop.py [seed]"""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STORY_PROMPTS = ["Tell me about a time a customer or stakeholder disagreed with your technical approach.",
                 "Tell me about a time you shipped something under a hard deadline. What did you cut?",
                 "Tell me about a production problem you owned from alert to fix.",
                 "Tell me about a time you had to learn a new technology fast to unblock someone.",
                 "Tell me about a decision you got wrong. What did you change afterwards?",
                 "Tell me about a time you said no to a request, and how you said it."]
SECURITY = ["Threat-model the design in data/design.md and rank your top three.",
            "How would you stop one tenant's data showing up in another tenant's RAG answers? How would you test it?",
            "An agent can call a refund API. What controls do you put around that tool?"]
rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else None)
case = rnd.choice(json.load(open(os.path.join(HERE, "data", "cases.json"))))
push = rnd.choice(json.load(open(os.path.join(HERE, "data", "pushback.json"))))
plan = [(5, "Intro: your 60-second story of who you are and why FDE"),
        (20, f"Case: {case['title']}. Customer opens: \"{case['opening']}\" Run discovery (step 1), then sketch the first design."),
        (5, f"Pushback: \"{push['customer']}\""),
        (15, "Behavioural: " + " / ".join(rnd.sample(STORY_PROMPTS, 2))),
        (10, "Security: " + rnd.choice(SECURITY)),
        (5, "Your questions for them")]
t = 0
for mins, what in plan:
    print(f"{t:02d}-{t + mins:02d} min  {what}"); t += mins
print(f"\ntotal {t} min")
