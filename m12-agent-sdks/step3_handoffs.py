"""Step 3. Several agents: a triage agent hands the conversation to a specialist. In the SDK a handoff is a tool
called transfer_to_<agent>; the specialist then owns the conversation."""
from agents import Agent, Runner
from sdk import model
from step2_agents_sdk import get_order, refund_policy

refunds = Agent(name="refunds_agent", model=model, tools=[get_order, refund_policy],
                handoff_description="Refunds, damaged items and money back.",
                instructions="You handle refunds. Check the order and the policy before you answer. Never promise more than the policy.")
orders = Agent(name="order_status_agent", model=model, tools=[get_order],
               handoff_description="Where an order is, delivery dates.",
               instructions="You answer order status questions from the order record only.")
triage = Agent(name="triage_agent", model=model, handoffs=[refunds, orders],
               instructions="Decide who should handle the customer's message and hand off. Don't answer yourself.")

if __name__ == "__main__":
    for q in ["My phone ORD-1002 arrived with a cracked screen, I want my money back.", "Where is ORD-1004?"]:
        res = Runner.run_sync(triage, q, max_turns=8)
        tools = [getattr(i.raw_item, "name", "") for i in res.new_items if type(i).__name__ == "ToolCallItem"]
        print(f"Q: {q}\n   handled by: {res.last_agent.name}\n   tool calls: {tools}\n   answer: {res.final_output[:140]}\n")
    print("Notice the order agent can't refund: it has no policy tool. Splitting agents is worth it when tools or")
    print("permissions differ, as here. If every agent would get the same tools, keep one agent (module 5).")
