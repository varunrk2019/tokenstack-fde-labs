"""BUG 3: the fact check is case-sensitive, so 'UPI' in the reply doesn't match 'upi' in the golden set."""


def facts_present(must_include, reply):
    return all(m in reply for m in must_include)
