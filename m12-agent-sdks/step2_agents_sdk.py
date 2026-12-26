"""Step 2. The same agent with the OpenAI Agents SDK: tools are plain functions with type hints and docstrings,
the SDK writes the JSON schemas and runs the loop."""
import json
from agents import Agent, Runner, function_tool
from sdk import model
import shop


@function_tool
def get_order(order_id: str) -> str:
    """Look up an order by id like ORD-1004."""
    return shop.get_order(order_id)


@function_tool
def refund_policy(topic: str) -> str:
    """Read a policy section: returns, damaged, late or approval."""
    return shop.refund_policy(topic)


support = Agent(name="ShopKart support", instructions="You are ShopKart support. Use tools for facts. Be brief.",
                tools=[get_order, refund_policy], model=model)

if __name__ == "__main__":
    print("Schema the SDK wrote for get_order:", json.dumps(get_order.params_json_schema))
    res = Runner.run_sync(support, "My order ORD-1004 is late. What do I get?", max_turns=6)
    for item in res.new_items:
        print("  ", type(item).__name__, str(getattr(item, "raw_item", ""))[:90].replace("\n", " "))
    print("\nfinal:", res.final_output)
    import os
    n = sum(1 for l in open(os.path.abspath(__file__)) if l.strip() and not l.strip().startswith(("#", '"""')))
    print(f"\nThis file: about {n} lines, and no loop to write. In exchange you no longer see the loop:")
    print("read what it sends with tracing (lab 8) or by pointing it at a logging proxy.")
