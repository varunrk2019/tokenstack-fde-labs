"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_tool_schema import get_order
prop = get_order.params_json_schema["properties"]["order_id"]
check("b1_tool_schema", prop.get("type") == "string", f"schema for order_id is {prop}; the model needs a type")

from b2_guard import tripwire
check("b2_guard", tripwire(3) and tripwire(5) and not tripwire(0), f"score 0 -> {tripwire(0)}, score 3 -> {tripwire(3)}")

os.environ["REFUND_API_KEY"] = "sk-live-abc"
from b3_instructions import instructions
check("b3_instructions", "sk-" not in instructions(), "the prompt must not contain the API key")

from b4_cost import run_cost
calls = [{"prompt_tokens": 900, "completion_tokens": 30}, {"prompt_tokens": 1100, "completion_tokens": 25}, {"prompt_tokens": 1300, "completion_tokens": 120}]
want = (900 + 1100 + 1300) * 0.80 / 1e6 + (30 + 25 + 120) * 4.00 / 1e6
check("b4_cost", abs(run_cost(calls) - want) < 1e-12, f"got ${run_cost(calls):.6f}, a 3-call run costs ${want:.6f}")
