"""An append-only audit log where each entry includes the hash of the one before (a hash chain), so changing or
deleting an old entry shows. The chain alone can't show a cut-off end, or a chain that was rewritten to the end: for
that, keep the newest hash (the head) somewhere the application can't write, and compare."""
import hashlib, json, time


def entry_hash(e):
    return hashlib.sha256(json.dumps({k: v for k, v in e.items() if k != "hash"}, sort_keys=True).encode()).hexdigest()


class AuditLog:
    def __init__(self): self.entries = []

    def append(self, actor, on_behalf_of, action, target, decision, details):
        prev = self.entries[-1]["hash"] if self.entries else "0" * 64
        e = {"ts": round(time.time(), 3), "actor": actor, "on_behalf_of": on_behalf_of, "action": action, "target": target,
             "decision": decision, "details": details, "prev": prev}
        e["hash"] = entry_hash(e)
        self.entries.append(e); return e

    def head(self): return self.entries[-1]["hash"] if self.entries else "0" * 64

    def verify(self, kept_head=None):
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            if e["prev"] != prev or entry_hash(e) != e["hash"]:
                return False, f"entry {i} was changed or an entry before it was removed"
            prev = e["hash"]
        if kept_head is not None and prev != kept_head: return False, "the newest hash isn't the one you kept: entries are missing or rewritten"
        return True, f"{len(self.entries)} entries intact"
