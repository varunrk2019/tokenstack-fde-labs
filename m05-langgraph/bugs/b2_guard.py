"""BUG 2: the supervisor's choice is used as is. An unknown worker crashes the graph; a looping model never stops."""
WORKERS = ["orders", "policy", "writer"]
MAX_TURNS = 6


def choose_next(model_choice, turns, work):
    return model_choice
