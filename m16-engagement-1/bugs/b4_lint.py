"""BUG 4: flag deliverables whose acceptance criterion has no number in it."""


def unmeasurable(deliverables):
    return [d for d, a in deliverables if not any(c.isdigit() for c in d)]
