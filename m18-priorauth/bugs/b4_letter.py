"""BUG 4: a request-for-information letter must not contain clinical judgement words."""
BANNED = ["denied", "not medically necessary", "rejected"]


def clean(letter):
    return not any(b in letter for b in BANNED)
