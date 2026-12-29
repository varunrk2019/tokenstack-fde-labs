"""Step 4. Audit logging: who did what, for whom, when, and what was decided, in a log that shows tampering.
Personal data in details is masked (lab 9)."""
import copy
from audit import AuditLog, entry_hash

log = AuditLog()
log.append("shopkart-agent", "meena@bank.example", "get_order", "ORD-1002", "allowed", {"fields": ["status", "amount"]})
log.append("shopkart-agent", "meena@bank.example", "create_refund", "ORD-1002", "needs_approval", {"amount": 7999, "card": "<CARD_1>"})
log.append("ravi@bank.example", "ravi@bank.example", "approve_refund", "ORD-1002", "approved", {"amount": 7999})
log.append("shopkart-agent", "sara@bank.example", "get_order", "ORD-1002", "denied", {"reason": "region"})
for e in log.entries:
    print(f"{e['actor']:15} for {e['on_behalf_of']:15} {e['action']:15} {e['target']:9} {e['decision']:15} {e['hash'][:10]}")
print("\nverify:", log.verify())
kept = log.head()                                                  # copy this to storage the app can't write
saved = copy.deepcopy(log.entries)
log.entries[2]["details"]["amount"] = 79990                       # someone edits the approved amount
print("entry 2 edited:              ", log.verify())
log.entries[2]["hash"] = entry_hash(log.entries[2])                # ... and recomputes that entry's hash
print("entry 2's hash recomputed:   ", log.verify())
log.entries = saved[:-1]                                           # someone cuts off the newest entry
print("last entry deleted:          ", log.verify())
print("same, with the kept hash:    ", log.verify(kept))
print("""
Ship the log to storage the application can't rewrite (write-once buckets, a SIEM), keep it as long as the
customer's policy says, and make sure every tool call, approval and denial lands in it, not just errors.""")
