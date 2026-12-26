"""BUG 3: hash for an audit entry. prev_hash is the previous entry's hash."""
import hashlib, json


def entry_hash(entry, prev_hash):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
