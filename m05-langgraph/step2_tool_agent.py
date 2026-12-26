"""Step 2. The agent loop from module 1, as a graph: model node <-> tool node, until the model stops calling tools."""
import os
from typing import Annotated, TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
import json
import support


@tool
def get_order(order_id: str) -> str:
    """Look up an order by id, like ORD-1002. Returns item, amount in rupees, status and days since delivery."""
    return json.dumps(support.get_order(order_id) or {"error": "not found"})


@tool
def refund_policy(topic: str) -> str:
    """Read one section of the refund policy. topic is one of: returns, damaged, late, approval."""
    return support.policy_section(topic)


llm = ChatOpenAI(base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"), api_key="ollama",
                 model=os.getenv("LLM_MODEL", "qwen2.5:3b"), temperature=0).bind_tools([get_order, refund_policy])


class S(TypedDict):
    messages: Annotated[list, add_messages]     # this reducer appends messages and matches tool results to calls


def agent(s):
    return {"messages": [llm.invoke(s["messages"])]}


g = StateGraph(S)
g.add_node("agent", agent)
g.add_node("tools", ToolNode([get_order, refund_policy]))
g.add_edge(START, "agent")
g.add_conditional_edges("agent", tools_condition)      # tool calls? go to "tools", else END
g.add_edge("tools", "agent")
app = g.compile()

q = "The smartphone in ORD-1002 arrived with a cracked screen. What can I get?"
out = app.invoke({"messages": [SystemMessage("You are a support assistant. Use the tools. Never invent amounts."), HumanMessage(q)]},
                 {"recursion_limit": 10})
for m in out["messages"]:
    calls = getattr(m, "tool_calls", None)
    body = f"calls {[(c['name'], c['args']) for c in calls]}" if calls else (m.content or "")[:150]
    print(f"{m.type:>6}: {body}")
print("\nrecursion_limit=10 stops a model that loops forever on tools. Always set one.")
print("Notice: the model can SAY a refund amount, but nothing here pays. Paying stays in code (step 4).")
