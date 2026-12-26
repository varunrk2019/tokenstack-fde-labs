"""Exercise 2 solution: see every model call the SDK makes, without sending traces to anyone, by wrapping the
HTTP client. Prints the number of calls, tokens and the tools offered on each call."""
import json, httpx, os
import _path  # noqa: F401
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled
from common.llm import BASE_URL, MODEL
from step2_agents_sdk import get_order, refund_policy

set_tracing_disabled(True)
seen = []


async def log_request(req):
    if req.url.path.endswith("/chat/completions"):
        body = json.loads(req.content)
        seen.append({"messages": len(body["messages"]), "tools": [t["function"]["name"] for t in body.get("tools", [])]})


client = AsyncOpenAI(base_url=BASE_URL, api_key=os.getenv("LLM_API_KEY", "ollama"), http_client=httpx.AsyncClient(event_hooks={"request": [log_request]}))
agent = Agent(name="support", instructions="Use tools for facts.", tools=[get_order, refund_policy],
              model=OpenAIChatCompletionsModel(model=MODEL, openai_client=client))
res = Runner.run_sync(agent, "My order ORD-1004 is late. What do I get?", max_turns=6)
for i, c in enumerate(seen, 1):
    print(f"call {i}: {c['messages']} messages sent, tools offered {c['tools']}")
print(f"\n{len(seen)} model calls for one question. Each call resends the whole conversation, which is why cost grows")
print("with every turn (bug 4).")
