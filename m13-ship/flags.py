"""Feature flags read from a file on every request (cheap: re-read only when the file changes), so on-call can turn a
feature off in seconds without a deploy. In production this is LaunchDarkly, Unleash, a config service or a ConfigMap."""
import json, os
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "flags.json")
_cache = {"mtime": None, "flags": {}}


def get(name, default=False):
    try:
        m = os.path.getmtime(PATH)
        if m != _cache["mtime"]:
            _cache.update(mtime=m, flags=json.load(open(PATH)))
    except FileNotFoundError:
        return default
    return _cache["flags"].get(name, default)
