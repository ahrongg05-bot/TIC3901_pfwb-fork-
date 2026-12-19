# tests/backend_tests/test_post_recurring_transactions.py
# Tests for adding overdue recurring bills to `transactions`
# (advance_past_due / check_bills in backend/services/reminders.py).
#
# Every test passes a fixed `today` so results don't depend on when they're run.
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import select

from backend.models import Budget, Category, RecurringTransaction, Reminder, Transaction
from backend.services.reminders import advance_past_due, check_bills

TODAY = date(2026, 12, 12)


@pytest.fixture
def category(db):
    c = Category(name="Bills")
    db.add(c)
    db.commit()
    return c


def make_bill(db, user, next_date, **fields):
    defaults = {
        "description": "Netflix",
        "amount": Decimal("19.90"),
        "transaction_type": "expense",
        "frequency": "monthly",
        "active": True,
        "alert_days": 3,
    }
    bill = RecurringTransaction(user_id=user.id, next_date=next_date, **{**defaults, **fields})
    db.add(bill)
    db.commit()
    return bill


def transactions_for(db, user):
    return db.scalars(
        select(Transaction)
        .where(Transaction.user_id == user.id)
        .order_by(Transaction.transaction_date)
    ).all()


def dates(txs):
    return [t.transaction_date for t in txs]


# ---------- when a bill is added ----------


def test_bill_due_yesterday_is_added_dated_on_due_date(db, user):
    bill = make_bill(db, user, date(2026, 12, 11))
    advance_past_due(db, TODAY)
    db.commit()
    assert dates(transactions_for(db, user)) == [date(2026, 12, 11)]
    assert bill.next_date == date(2027, 1, 11)


def test_bill_due_today_is_not_added_yet(db, user):
    # Its reminder should still show today, so nothing is added and the date stays.
    bill = make_bill(db, user, TODAY)
    advance_past_due(db, TODAY)
    db.commit()
    assert transactions_for(db, user) == []
    assert bill.next_date == TODAY


def test_bill_due_today_is_added_the_next_day(db, user):
    bill = make_bill(db, user, TODAY)
    advance_past_due(db, date(2026, 12, 13))
    db.commit()
    assert dates(transactions_for(db, user)) == [TODAY]
    assert bill.next_date == date(2027, 1, 12)


def test_future_bill_is_not_added(db, user):
    make_bill(db, user, date(2026, 12, 20))
    advance_past_due(db, TODAY)
    db.commit()
    assert transactions_for(db, user) == []


@pytest.mark.parametrize(
    "fields",
    [
        {"active": False},
        {"frequency": "quarterly"},  # unknown frequency
    ],
)
def test_skipped_bills_add_nothing_and_keep_their_date(db, user, fields):
    bill = make_bill(db, user, date(2026, 12, 1), **fields)
    advance_past_due(db, TODAY)
    db.commit()
    assert transactions_for(db, user) == []
    assert bill.next_date == date(2026, 12, 1)


def test_bill_without_next_date_adds_nothing(db, user):
    make_bill(db, user, None)
    advance_past_due(db, TODAY)
    db.commit()
    assert transactions_for(db, user) == []


# ---------- catching up missed periods ----------


def test_each_missed_month_gets_its_own_transaction(db, user):
    bill = make_bill(db, user, date(2026, 9, 15))  # missed Sep, Oct, Nov
    advance_past_due(db, TODAY)
    db.commit()
    assert dates(transactions_for(db, user)) == [
        date(2026, 9, 15),
        date(2026, 10, 15),
        date(2026, 11, 15),
    ]
    assert bill.next_date == date(2026, 12, 15)


def test_missed_weeks_up_to_yesterday(db, user):
    bill = make_bill(db, user, date(2026, 11, 28), frequency="weekly")
    advance_past_due(db, TODAY)
    db.commit()
    # 12 Dec is today, so it's not added yet.
    assert dates(transactions_for(db, user)) == [date(2026, 11, 28), date(2026, 12, 5)]
    assert bill.next_date == TODAY


def test_catch_up_follows_anchor_day(db, user):
    make_bill(db, user, date(2026, 10, 31), anchor_day=31)
    advance_past_due(db, TODAY)
    db.commit()
    assert dates(transactions_for(db, user)) == [date(2026, 10, 31), date(2026, 11, 30)]


# ---------- what goes into the transaction ----------


def test_transaction_copies_the_bill(db, user, category):
    make_bill(db, user, date(2026, 12, 11), category_id=category.id)
    advance_past_due(db, TODAY)
    db.commit()
    [tx] = transactions_for(db, user)
    assert tx.amount == Decimal("19.90")
    assert tx.transaction_type == "expense"
    assert tx.description == "Netflix"
    assert tx.category_id == category.id
    assert tx.category_source == "user"


def test_bill_without_category_has_no_category_source(db, user):
    make_bill(db, user, date(2026, 12, 11))
    advance_past_due(db, TODAY)
    db.commit()
    [tx] = transactions_for(db, user)
    assert tx.category_id is None
    assert tx.category_source is None


def test_income_bill_is_added_as_income(db, user):
    make_bill(db, user, date(2026, 12, 1), description="Salary", transaction_type="income")
    advance_past_due(db, TODAY)
    db.commit()
    [tx] = transactions_for(db, user)
    assert tx.transaction_type == "income"


# ---------- check_bills: no duplicates, budget alerts ----------


def test_running_check_bills_twice_adds_once(db, user):
    make_bill(db, user, date(2026, 12, 11))
    check_bills(db, TODAY)
    check_bills(db, TODAY)
    assert len(transactions_for(db, user)) == 1


def test_check_bills_saves_the_transactions(db, user):
    # check_bills commits; a fresh query must see the row and the moved date.
    bill = make_bill(db, user, date(2026, 12, 11))
    check_bills(db, TODAY)
    db.expire_all()
    assert len(transactions_for(db, user)) == 1
    assert bill.next_date == date(2027, 1, 11)


def make_budget(db, user, category, amount="20.00", warn_at_percent=80):
    budget = Budget(
        user_id=user.id,
        category_id=category.id,
        amount=Decimal(amount),
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 31),
        warn_at_percent=warn_at_percent,
    )
    db.add(budget)
    db.commit()
    return budget


def budget_reminders(db, budget):
    return db.scalars(
        select(Reminder).where(Reminder.type == "budget", Reminder.ref_id == budget.id)
    ).all()


def test_added_expense_triggers_budget_alert(db, user, category):
    # 19.90 of a 20.00 budget is over the 80% warning line.
    budget = make_budget(db, user, category)
    make_bill(db, user, date(2026, 12, 11), category_id=category.id)
    check_bills(db, TODAY)
    assert len(budget_reminders(db, budget)) == 1
    db.refresh(budget)
    assert budget.alert_sent is True


def test_added_expense_under_budget_line_gives_no_alert(db, user, category):
    budget = make_budget(db, user, category, amount="100.00")
    make_bill(db, user, date(2026, 12, 11), category_id=category.id)
    check_bills(db, TODAY)
    assert budget_reminders(db, budget) == []


def test_added_income_never_triggers_budget_alert(db, user, category):
    budget = make_budget(db, user, category)
    make_bill(db, user, date(2026, 12, 11), category_id=category.id, transaction_type="income")
    check_bills(db, TODAY)
    assert budget_reminders(db, budget) == []
