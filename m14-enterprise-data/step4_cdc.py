"""Step 4. Keeping an AI's knowledge fresh with change data capture: copy only what changed since the last sync,
using a watermark, and handle deletes. Compares a full re-index with incremental syncs over a simulated day."""
import random

R = random.Random(5)
source = {f"DOC-{i:04d}": {"text": f"policy text v1 for doc {i}", "updated": 0, "deleted": False} for i in range(5000)}
index, watermark, embedded = {}, -1, 0


def sync():
    """Pick up rows changed after the watermark. Rows with the same timestamp as the watermark are re-read (>=) and
    de-duplicated, because a writer may commit another row with that exact time after we read."""
    global watermark, embedded
    changed = [(k, v) for k, v in source.items() if v["updated"] >= watermark]
    for k, v in changed:
        if v["deleted"]: index.pop(k, None)
        elif index.get(k) != v["text"]:
            index[k] = v["text"]; embedded += 1
    watermark = max([v["updated"] for _, v in changed], default=watermark)
    return len(changed)


sync(); first = embedded
print(f"initial load: {first:,} documents embedded")
for hour in range(1, 25):
    for _ in range(R.randint(10, 40)):                        # edits during the hour
        k = f"DOC-{R.randrange(5000):04d}"; source[k].update(text=f"policy text v{hour + 1} for {k}", updated=hour)
    if hour == 12: source["DOC-0007"].update(deleted=True, updated=hour)
    sync()
inc = embedded - first
print(f"24 hourly incremental syncs: {inc:,} documents re-embedded")
print(f"24 hourly full re-indexes:   {24 * 5000:,} documents re-embedded ({24 * 5000 / max(inc, 1):.0f}x more work)")
print(f"DOC-0007 deleted at hour 12; still in the index? {'DOC-0007' in index}")
stale = sum(1 for k, v in source.items() if not v["deleted"] and index.get(k) != v["text"])
print(f"documents stale after the last sync: {stale}")
print("""
In production the change feed comes from the database's log (Debezium on Postgres or MySQL, DynamoDB Streams,
SharePoint or Drive change APIs) rather than a timestamp scan, but the ideas are the same: a watermark, deletes
as tombstones, idempotent re-runs, and a nightly full check that counts drift.""")
