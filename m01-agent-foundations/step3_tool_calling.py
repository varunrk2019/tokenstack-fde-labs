"""Step 3: the same agent with native function calling.

The model returns structured tool calls (name + JSON arguments) instead of text we parse.
This is how OpenAI, Anthropic, Gemini and Ollama all do it today.
"""
import json, sys
from common.llm import chat, usage_line
from tools import TOOLS, TOOL_SCHEMAS

MAX_STEPS = 6


def run(question, verbose=True):
    msgs = [{"role": "system", "content": "Use the tools for facts and for all arithmetic. Then answer in one sentence."},
            {"role": "user", "content": question}]
    for step in range(1, MAX_STEPS + 1):
        m = chat(msgs, tools=TOOL_SCHEMAS)
        if not m.tool_calls:
            return m.content
        msgs.append({"role": "assistant", "content": m.content or "",
                     "tool_calls": [tc.model_dump() for tc in m.tool_calls]})
        for tc in m.tool_calls:
            args = json.loads(tc.function.arguments or "{}")
            fn = TOOLS.get(tc.function.name)
            out = fn(**args) if fn else f"ERROR: unknown tool {tc.function.name}"
            if verbose:
                print(f"step {step}: {tc.function.name}({args}) -> {out}")
            msgs.append({"role": "tool", "tool_call_id": tc.id, "content": out})
    return "STOPPED: step limit"


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else \
        "Which has more employees per office, Acme Robotics or Orbit Fintech, and by how many?"
    print("QUESTION:", q)
    print("ANSWER:", run(q))
    print(usage_line())
