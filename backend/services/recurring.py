# backend/services/recurring.py
# Date maths for recurring transactions. anchor_day keeps a bill on its real day of
# the month, so a bill due on the 31st goes 31 Jan -> 28 Feb -> 31 Mar, not 28 Mar.
from calendar import monthrange
from datetime import date, timedelta

MONTHLY_FREQUENCIES = ("monthly", "yearly")


def default_anchor_day(frequency: str, next_date: date | None) -> int | None:
    """anchor_day to store when the client doesn't send one."""
    if frequency in MONTHLY_FREQUENCIES and next_date is not None:
        return next_date.day
    return None


def next_due(current: date, frequency: str, anchor_day: int | None = None) -> date:
    """The due date after `current`. Use this when rolling next_date forward."""
    if frequency == "daily":
        return current + timedelta(days=1)
    if frequency == "weekly":
        return current + timedelta(weeks=1)
    months = 1 if frequency == "monthly" else 12
    y, m = divmod(current.month - 1 + months, 12)
    year, month = current.year + y, m + 1
    day = min(anchor_day or current.day, monthrange(year, month)[1])
    return date(year, month, day)
