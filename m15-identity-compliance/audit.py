"""An append-only audit log where each entry includes the hash of the one before (a hash chain), so changing or
deleting an old entry breaks every hash after it."""
import hashlib, json, time


class AuditLog:
    def __init__(self): self.entries = []

    def append(self, actor, on_behalf_of, action, target, decision, details):
        prev = self.entries[-1]["hash"] if self.entries else "0" * 64
        e = {"ts": round(time.time(), 3), "actor": actor, "on_behalf_of": on_behalf_of, "action": action, "target": target,
             "decision": decision, "details": details, "prev": prev}
        e["hash"] = hashlib.sha256(json.dumps({k: v for k, v in e.items() if k != "hash"}, sort_keys=True).encode()).hexdigest()
        self.entries.append(e); return e

    def verify(self):
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            body = {k: v for k, v in e.items() if k != "hash"}
            if e["prev"] != prev or hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != e["hash"]:
                return False, f"entry {i} was changed or an entry before it was removed"
            prev = e["hash"]
        return True, f"{len(self.entries)} entries intact"
