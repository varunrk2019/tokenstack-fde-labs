"""A small agent loop with the limits interviewers look for: a step cap, loop detection, a token budget, and a trace."""
import json
from common.llm import chat, USAGE


def run(system, user, tools, impl, max_steps=8, max_repeats=2, token_budget=20000, model_fn=None):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    trace, seen = [], {}
    for step in range(max_steps):
        msg = (model_fn or (lambda m: chat(m, tools=tools)))(msgs)
        if not getattr(msg, "tool_calls", None):
            trace.append(("answer", msg.content)); return msg.content, trace, "done"
        msgs.append({"role": "assistant", "content": msg.content, "tool_calls": [tc.model_dump() if hasattr(tc, "model_dump") else tc for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            fn = tc.function.name if hasattr(tc, "function") else tc["function"]["name"]
            args = tc.function.arguments if hasattr(tc, "function") else tc["function"]["arguments"]
            key = (fn, json.dumps(json.loads(args), sort_keys=True))          # same tool, same arguments
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > max_repeats:
                trace.append(("stopped", f"{fn} called {seen[key]} times with the same arguments")); return None, trace, "loop"
            out = impl[fn](**json.loads(args))
            trace.append((fn, args, out[:90]))
            msgs.append({"role": "tool", "tool_call_id": tc.id if hasattr(tc, "id") else tc["id"], "content": out})
        if USAGE["prompt_tokens"] + USAGE["completion_tokens"] > token_budget:
            trace.append(("stopped", "token budget")); return None, trace, "budget"
    trace.append(("stopped", "step cap")); return None, trace, "steps"
