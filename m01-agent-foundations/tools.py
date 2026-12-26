"""Plain Python tools the agents can call. Tools are just functions with a clear contract."""
import ast, json, operator, os

HERE = os.path.dirname(os.path.abspath(__file__))
COMPANIES = json.load(open(os.path.join(HERE, "data", "companies.json")))

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.USub: operator.neg, ast.Mod: operator.mod}


def calculator(expression: str) -> str:
    """Safely evaluate arithmetic like '120 / 800 * 100'. No eval(), so no code injection."""
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("only numbers and + - * / ** % are allowed")
    try:
        v = ev(ast.parse(expression, mode="eval").body)
        return str(round(v, 6))
    except Exception as e:
        return f"ERROR: {e}"


def company_lookup(name: str) -> str:
    """Return facts about a company from our small local 'CRM enrichment' file."""
    for k, v in COMPANIES.items():
        if k.lower() == name.strip().lower():
            return json.dumps({"company": k, **v})
    close = [k for k in COMPANIES if name.strip().lower().split()[0] in k.lower()]
    return f"ERROR: no company named '{name}'." + (f" Did you mean: {', '.join(close)}?" if close else "")


TOOLS = {"calculator": calculator, "company_lookup": company_lookup}

# The same tools described as JSON Schema, for native function calling (step 3).
TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "calculator", "description": "Evaluate an arithmetic expression. Use for any maths.",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string", "description": "e.g. 120 / 800"}},
                       "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "company_lookup", "description": "Get industry, country, employees, revenue_cr (revenue in crore rupees) and offices for a company.",
        "parameters": {"type": "object", "properties": {"name": {"type": "string", "description": "Exact company name"}},
                       "required": ["name"]}}},
]
