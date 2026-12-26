"""Exercise 1 solution: 'break glass' emergency access. A support lead can get temporary admin rights in an
incident, but only with a reason, for 30 minutes, with an alert and an audit entry that can't be skipped."""
import time
import _path  # noqa: F401
from audit import AuditLog

log, grants = AuditLog(), {}


def break_glass(user, reason, minutes=30):
    if len(reason.strip()) < 15: raise ValueError("give a real reason")
    grants[user] = time.time() + minutes * 60
    log.append(user, user, "break_glass", "admin", "granted", {"reason": reason, "minutes": minutes})
    print(f"ALERT to security on-call: {user} used break-glass: {reason}")


def has_admin(user, now=None):
    return grants.get(user, 0) > (now or time.time())


break_glass("ravi@bank.example", "INC-2291: refunds stuck, need to replay the queue")
print("admin now:", has_admin("ravi@bank.example"), "| in 31 minutes:", has_admin("ravi@bank.example", time.time() + 31 * 60))
print("audit:", log.entries[-1]["action"], log.entries[-1]["details"], log.verify())
