"""Exercise 2 solution: stop an agent that repeats the same tool call (a common real failure)."""
import _path, json


class LoopGuard:
    def __init__(self, max_repeats=2):
        self.seen, self.max = {}, max_repeats

    def check(self, tool, args):
        key = tool + json.dumps(args, sort_keys=True)
        self.seen[key] = self.seen.get(key, 0) + 1
        return self.seen[key] <= self.max


if __name__ == "__main__":
    g = LoopGuard()
    calls = [("company_lookup", {"name": "Acme Robotics"})] * 3 + [("calculator", {"expression": "1+1"})]
    for t, a in calls:
        print(t, a, "->", "run" if g.check(t, a) else "BLOCKED: repeated call; tell the model to try something else")
    # In step 3, call g.check(tc.function.name, args) before running a tool, and send the BLOCKED
    # text back as the tool result instead of running it.
