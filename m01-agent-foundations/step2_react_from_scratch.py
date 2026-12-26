"""Step 2: a ReAct agent in about 60 lines, with no framework.

ReAct = Reason + Act. The model writes a Thought, picks an Action (a tool),
we run the tool and paste back an Observation, and repeat until a Final Answer.
"""
import json, re, sys
from common.llm import chat, usage_line
from tools import TOOLS

SYSTEM = """You answer questions by using tools. Tools:
- company_lookup: input {"name": "<company>"}. Returns industry, country, employees, revenue_cr (crore rupees), offices.
- calculator: input {"expression": "<arithmetic>"}. Returns the number.

Use EXACTLY this format, one step at a time:
Thought: <your reasoning>
Action: <tool name>
Action Input: <JSON>

After you see an Observation you continue. When you know the answer write:
Thought: <reasoning>
Final Answer: <answer>"""

MAX_STEPS = 6   # the guard rail every agent loop needs


def run(question):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    for step in range(1, MAX_STEPS + 1):
        reply = chat(msgs, stop=["Observation:"]).content or ""
        print(f"\n--- step {step} (model) ---\n{reply.strip()}")
        msgs.append({"role": "assistant", "content": reply})
        if "Final Answer:" in reply:
            return reply.split("Final Answer:", 1)[1].strip()
        m = re.search(r"Action:\s*(\w+)\s*Action Input:\s*(\{.*?\})", reply, re.S)
        if not m:
            obs = "ERROR: I could not find 'Action:' and 'Action Input:' with JSON. Use the format."
        elif m.group(1) not in TOOLS:
            obs = f"ERROR: unknown tool '{m.group(1)}'. Use one of {list(TOOLS)}."
        else:
            try:
                obs = TOOLS[m.group(1)](**json.loads(m.group(2)))
            except Exception as e:
                obs = f"ERROR: bad input ({e})"
        print(f"--- step {step} (tool) ---\nObservation: {obs}")
        msgs.append({"role": "user", "content": f"Observation: {obs}"})
    return "STOPPED: hit the step limit without an answer."


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else \
        "What is Northwind Logistics' revenue per employee, in lakh rupees? (1 crore = 100 lakh)"
    print("QUESTION:", q)
    print("\nANSWER:", run(q))
    print(usage_line())
