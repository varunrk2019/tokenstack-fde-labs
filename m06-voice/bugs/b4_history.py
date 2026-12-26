"""BUG 4: after the caller interrupts, the WHOLE reply goes into the history, including words they never heard."""


def history_after_barge_in(reply, heard_seconds, total_seconds):
    return reply
