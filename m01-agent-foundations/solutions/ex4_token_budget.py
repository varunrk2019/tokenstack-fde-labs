"""Exercise 4 solution: give the agent a token budget and stop cleanly when it is spent."""
import _path
import step3_tool_calling as s3
from common import llm

BUDGET = 3000   # prompt + output tokens for one question


def run_with_budget(q):
    start = llm.USAGE["prompt_tokens"] + llm.USAGE["completion_tokens"]
    orig = llm.chat

    def guarded(*a, **k):
        used = llm.USAGE["prompt_tokens"] + llm.USAGE["completion_tokens"] - start
        if used > BUDGET:
            raise RuntimeError(f"token budget spent: {used} > {BUDGET}")
        return orig(*a, **k)
    s3.chat = guarded
    try:
        return s3.run(q)
    except RuntimeError as e:
        return f"STOPPED: {e}"
    finally:
        s3.chat = orig


if __name__ == "__main__":
    print(run_with_budget("Which has more employees per office, Acme Robotics or Orbit Fintech?"))
    print(llm.usage_line())
