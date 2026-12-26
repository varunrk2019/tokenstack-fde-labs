"""BUG 1. A user says: 'Acme's revenue per employee came out as 36 lakh, but my spreadsheet says 36.54.'"""
import ast, operator
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.floordiv,
        ast.Pow: operator.pow, ast.USub: operator.neg}


def calculator(expression: str) -> str:
    def ev(n):
        if isinstance(n, ast.Constant): return n.value
        if isinstance(n, ast.BinOp): return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp): return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("bad")
    return str(ev(ast.parse(expression, mode="eval").body))
