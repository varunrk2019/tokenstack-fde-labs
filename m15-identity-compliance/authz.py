"""Who may do what: roles grant permissions (RBAC), attributes narrow them (ABAC), and the agent acts with the
signed-in user's rights, never its own. A person can hold two powers that must not be used on the same request, so
approving also checks WHO asked (dynamic separation of duties)."""
ROLE_PERMS = {
    "support": {"order:read", "policy:read", "refund:request"},
    "support_lead": {"order:read", "policy:read", "refund:request", "refund:approve"},
    "finance": {"order:read", "report:read"},
    "admin": {"user:manage"},                                   # admins manage users; they don't approve refunds
}
TOOL_NEEDS = {"get_order": "order:read", "refund_policy": "policy:read", "create_refund": "refund:request",
              "approve_refund": "refund:approve", "revenue_report": "report:read"}


def can(user, tool, resource=None):
    need = TOOL_NEEDS.get(tool)
    if need is None:
        return False, f"unknown tool {tool}: denied by default"
    perms = set().union(*(ROLE_PERMS.get(g, set()) for g in user["groups"]))
    if need not in perms:
        return False, f"needs {need}"
    if resource and resource.get("region") and resource["region"] != user.get("region"):
        return False, f"region {resource['region']} not allowed for a {user.get('region')} user"   # an attribute rule
    if tool == "approve_refund":                                # roles can't see this: compare the two people
        asked_by = (resource or {}).get("requested_by")
        if not asked_by: return False, "no record of who asked for this refund"
        if asked_by == user.get("id"): return False, "nobody approves their own request"
    return True, "ok"
