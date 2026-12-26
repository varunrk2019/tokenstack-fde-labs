"""BUG 4: decide whether to keep a change in a self-improving loop. acc(rules, data) returns accuracy."""


def keep_change(acc, old_rules, new_rules, train, val):
    return acc(new_rules, train) > acc(old_rules, train)
