"""BUG 1: the audit log loses entries. Each node's list REPLACES the previous one."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    log: list


def build():
    g = StateGraph(State)
    g.add_node("a", lambda s: {"log": ["a ran"]})
    g.add_node("b", lambda s: {"log": ["b ran"]})
    g.add_edge(START, "a"); g.add_edge("a", "b"); g.add_edge("b", END)
    return g.compile()
