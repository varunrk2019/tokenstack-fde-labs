"""BUG 3: was the previous MRI within the policy's 12-month window?"""
import datetime as dt


def recent(previous, today):
    return (today - previous).days <= 12
