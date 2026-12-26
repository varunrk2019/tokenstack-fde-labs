"""BUG 4: is the handover ready? checklist maps item -> True/False; REQUIRED lists what must be there."""
REQUIRED = ["runbook", "on-call", "access removed", "eval gate in their pipeline"]


def ready(checklist):
    return all(checklist.get(item, True) for item in REQUIRED)
