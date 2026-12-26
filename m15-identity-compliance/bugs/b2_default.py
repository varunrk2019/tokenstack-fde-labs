"""BUG 2: decide whether a user may call a tool."""
TOOL_NEEDS = {"get_order": "order:read", "approve_refund": "refund:approve"}


def can(perms, tool):
    need = TOOL_NEEDS.get(tool)
    return need is None or need in perms
