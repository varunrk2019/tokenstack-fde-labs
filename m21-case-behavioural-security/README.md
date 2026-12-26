# Lab 21: case, customer, behavioural and security rounds (about 3 hours over a few days)

The non-coding rounds decide most FDE offers. This lab turns them into practice you can score: a customer who only answers what you ask, pushback lines you must handle, a checker for your own stories, and a design to threat-model.

## Setup
```bash
cd m21-case-behavioural-security
python3 -m venv .venv && source .venv/bin/activate
pip install pytest openai        # openai is only for the optional --llm flag
```
Everything runs with no model. `--llm` in step 1 uses your local Ollama model (default qwen2.5:3b) to make the customer sound less scripted.

## Steps
| Step | Run | What you practise | Good score |
|---|---|---|---|
| 1 | `python3 step1_discovery.py support` (or `returns`) | Discovery: who uses it, volume, today's process, data, success metric, risk, systems, constraints | 8/8 areas in 10 questions or fewer |
| 2 | edit `my/pushback.md`, run `python3 step2_pushback.py` | Saying no well: acknowledge, a number, an alternative, a question | 4/4 moves per reply, 15 to 30 s spoken |
| 3 | edit `my/stories.md`, run `python3 step3_star.py` | Your own stories in STAR form | 60 to 120 s each, "I" share 0.6+, a real result |
| 4 | read `data/design.md`, edit `my/threats.md`, run `python3 step4_threats.py` | Security round: threat-model an agent | 8/10, top three ranked by harm |
| 5 | `python3 step5_mock_loop.py` | A 60-minute timed loop that mixes all of it | Finish every block on time |

`my/questions.txt` is a full set of discovery questions for the support case: `python3 step1_discovery.py support --script my/questions.txt` shows 8/8. Then try the returns case on your own, without a script.

Reference answers are in `solutions/`. Read them after you write yours.

## Honest limits of the checkers
They look for structure (a number, a question, the four STAR parts, threat keywords). They can't tell whether an answer is good. Record yourself, listen back, and ask a friend to play the customer.

## Stories must be your own
Write only what you did. Use "I" for your part and "we" for the team's. If you can't back a number up, leave it out and describe the change in words. The example story in `my/stories.md` is made up to show the format; delete it.

## Bug hunt
`bugs/` has three planted bugs in the checkers. `bash tests/check_bugs.sh` proves the tests catch each one.

## Tests
`python3 -m pytest -q tests` should print 7 passed.
