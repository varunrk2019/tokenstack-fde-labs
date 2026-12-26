"""BUG 1: parse invoice dates from an Indian billing export (day/month/year)."""
from datetime import datetime


def parse(s):
    return datetime.strptime(s, "%m/%d/%Y").date()
