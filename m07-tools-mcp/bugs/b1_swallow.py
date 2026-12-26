"""BUG 1: the tool runner hides errors. The model gets an empty result and fills the gap with a guess."""


def run_tool(fn, **args):
    try:
        return str(fn(**args))
    except Exception:
        return ""
