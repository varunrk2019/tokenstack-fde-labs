"""BUG 2: recommendation from criteria results. status maps 'P1'..'P4' to True/False/None."""


def recommend(status):
    if status["P1"] is False or status["P4"] is False: return "deny"
    if status["P2"] is not True and not status["P3"]: return "need_info"
    return "approve"
