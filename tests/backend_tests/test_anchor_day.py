# tests/backend_tests/test_anchor_day.py
# Unit tests for normalise_anchor() in backend/services/reminders.py.
#
# These build RecurringTransaction objects in memory only (no database), since
# normalise_anchor just reads frequency / next_date and sets anchor_day.
# The date maths itself (next_occurrence, default_anchor_day) is covered in
# test_reminders.py.
from datetime import date

import pytest

from backend.models import RecurringTransaction
from backend.services.reminders import anchor_matches_next_date, normalise_anchor


def bill(frequency, next_date=None, anchor_day=None):
    return RecurringTransaction(frequency=frequency, next_date=next_date, anchor_day=anchor_day)


# ---------- daily / weekly: never have an anchor ----------


@pytest.mark.parametrize("frequency", ["daily", "weekly"])
@pytest.mark.parametrize("client_sent_anchor", [True, False])
def test_daily_and_weekly_always_clear_anchor(frequency, client_sent_anchor):
    r = bill(frequency, date(2027, 1, 10), anchor_day=10)
    normalise_anchor(r, client_sent_anchor)
    assert r.anchor_day is None


# ---------- monthly / yearly: anchor kept or taken from next_date ----------


@pytest.mark.parametrize("frequency", ["monthly", "yearly"])
def test_no_anchor_sent_takes_day_of_next_date(frequency):
    r = bill(frequency, date(2027, 1, 31))
    normalise_anchor(r, client_sent_anchor=False)
    assert r.anchor_day == 31


def test_sent_anchor_is_kept_even_if_next_date_is_clamped():
    # A bill due on the 31st, currently sitting on 28 Feb: keep 31.
    r = bill("monthly", date(2027, 2, 28), anchor_day=31)
    normalise_anchor(r, client_sent_anchor=True)
    assert r.anchor_day == 31


def test_sent_null_anchor_falls_back_to_next_date():
    r = bill("monthly", date(2027, 1, 5), anchor_day=None)
    normalise_anchor(r, client_sent_anchor=True)
    assert r.anchor_day == 5


def test_not_sent_overwrites_old_anchor():
    # e.g. a PATCH that only moved next_date: the stored anchor follows it.
    r = bill("monthly", date(2027, 3, 20), anchor_day=5)
    normalise_anchor(r, client_sent_anchor=False)
    assert r.anchor_day == 20


def test_monthly_without_next_date_has_no_anchor():
    r = bill("monthly", next_date=None)
    normalise_anchor(r, client_sent_anchor=False)
    assert r.anchor_day is None


# ---------- anchor_matches_next_date ----------


@pytest.mark.parametrize(
    "next_date, anchor, expected",
    [
        (date(2027, 1, 5), 5, True),
        (date(2027, 1, 5), 25, False),
        (date(2027, 2, 28), 31, True),  # anchor past month end -> last day
        (date(2027, 2, 28), 30, True),
        (date(2027, 2, 27), 31, False),  # not the last day of February
        (date(2028, 2, 28), 31, False),  # leap year: last day is the 29th
        (date(2028, 2, 29), 31, True),
        (date(2027, 1, 30), 31, False),  # January has a 31st
        (date(2027, 1, 5), None, True),  # nothing to compare
        (None, 25, True),
    ],
)
def test_anchor_matches_next_date(next_date, anchor, expected):
    assert anchor_matches_next_date(bill("monthly", next_date, anchor)) is expected
