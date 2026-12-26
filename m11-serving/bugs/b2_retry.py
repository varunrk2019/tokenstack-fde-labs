"""BUG 2: which HTTP results should be retried."""


def should_retry(status):
    return status >= 400
