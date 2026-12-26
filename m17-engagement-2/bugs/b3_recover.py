"""BUG 3: minutes to recover. Times are minutes since midnight."""


def time_to_recover(started, detected, fixed):
    return fixed - detected
