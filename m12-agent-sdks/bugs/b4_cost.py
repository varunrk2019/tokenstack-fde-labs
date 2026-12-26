"""BUG 4: the cost of one agent run, from the usage of each model call in the run."""


def run_cost(calls, price_in=0.80 / 1e6, price_out=4.00 / 1e6):
    last = calls[-1]
    return last["prompt_tokens"] * price_in + last["completion_tokens"] * price_out
