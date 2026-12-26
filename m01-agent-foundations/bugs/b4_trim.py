"""BUG 4. After a long chat the agent stops following its rules and starts answering in long essays."""


def trim(messages, max_chars=600):
    while messages and sum(len(m["content"]) for m in messages) > max_chars:
        messages.pop(0)
    return messages
