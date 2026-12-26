"""BUG 3: incremental sync. rows: list of (id, updated_at). Returns (rows to process, new watermark)."""


def changed_since(rows, watermark):
    picked = [r for r in rows if r[1] > watermark]
    return picked, max([r[1] for r in picked], default=watermark)
