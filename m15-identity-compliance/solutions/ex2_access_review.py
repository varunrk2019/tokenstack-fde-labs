"""Exercise 2 solution: a quarterly access review. List who has which powers, flag risky combinations and stale
accounts, and produce the list a manager signs (SOC 2 auditors ask for this evidence)."""
import _path  # noqa: F401
from authz import ROLE_PERMS

USERS = [{"user": "meena", "groups": ["support"], "last_login_days": 3}, {"user": "ravi", "groups": ["support_lead"], "last_login_days": 1},
         {"user": "old-contractor", "groups": ["support_lead"], "last_login_days": 120}, {"user": "anil", "groups": ["admin", "support_lead"], "last_login_days": 5}]
for u in USERS:
    perms = set().union(*(ROLE_PERMS[g] for g in u["groups"]))
    flags = []
    if {"refund:request", "refund:approve"} <= perms: flags.append("can request AND approve refunds")
    if "user:manage" in perms and len(perms) > 1: flags.append("admin with business powers")
    if u["last_login_days"] > 90: flags.append(f"no login for {u['last_login_days']} days: remove?")
    print(f"{u['user']:15} {sorted(perms)}\n{'':15} {'; '.join(flags) or 'ok'}")
print("\nSend to each person's manager to confirm or remove, and keep the signed list as evidence.")
