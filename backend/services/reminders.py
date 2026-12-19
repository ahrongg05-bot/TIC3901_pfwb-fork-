# backend/services/reminders.py
# Writes rows into `reminders`. Two triggers:
# 1. check_bills(db) - run every 6 hours (Step 5); also adds overdue recurring
#    items to `transactions`
# 2. check_budget(db, tx) - run right after a transaction is created or edited
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models.budget import Budget
from backend.models.recurring_transaction import RecurringTransaction
from backend.models.reminder import Reminder
from backend.models.transaction import Transaction


def _add_months(d: date, months: int, anchor_day: int | None = None) -> date:
    """Same day N months later, clamped to the month's last day (31 Jan + 1 -> 28/29 Feb).
    With anchor_day, aim for that day instead of d.day, so a bill anchored on the
    31st goes 31 Jan -> 28 Feb -> 31 Mar rather than drifting to the 28th."""
    total = d.month - 1 + months
    year, month = d.year + total // 12, total % 12 + 1
    day = min(anchor_day or d.day, monthrange(year, month)[1])
    return d.replace(year=year, month=month, day=day)


def next_occurrence(d: date, frequency: str, anchor_day: int | None = None) -> date | None:
    """The due date after d for this frequency, or None if the frequency is unknown.
    anchor_day only matters for monthly / yearly."""
    if frequency == "daily":
        return d + timedelta(days=1)
    if frequency == "weekly":
        return d + timedelta(weeks=1)
    if frequency == "monthly":
        return _add_months(d, 1, anchor_day)
    if frequency == "yearly":
        return _add_months(d, 12, anchor_day)
    return None


def default_anchor_day(frequency: str, next_date: date | None) -> int | None:
    """anchor_day to store when the client doesn't send one: the day of next_date,
    for monthly / yearly items only."""
    if frequency in ("monthly", "yearly") and next_date is not None:
        return next_date.day
    return None


def normalise_anchor(r: RecurringTransaction, client_sent_anchor: bool) -> None:
    """Keep anchor_day consistent with frequency and next_date.
    Daily / weekly items never have an anchor. For monthly / yearly items, keep
    the anchor the client sent; otherwise take it from next_date."""
    if r.frequency not in ("monthly", "yearly"):
        r.anchor_day = None
    elif not client_sent_anchor or r.anchor_day is None:
        r.anchor_day = default_anchor_day(r.frequency, r.next_date)


def anchor_matches_next_date(r: RecurringTransaction) -> bool:
    """True if next_date falls on anchor_day, or on the month's last day when the
    anchor is past the end of that month (anchor 31 on 28 Feb is fine).
    Also True when there's nothing to compare (no anchor or no next_date)."""
    if r.anchor_day is None or r.next_date is None:
        return True
    last_day = monthrange(r.next_date.year, r.next_date.month)[1]
    return r.next_date.day == min(r.anchor_day, last_day)


def advance_past_due(db: Session, today: date | None = None) -> list[Transaction]:
    """For every active recurring item whose next_date has passed, add a transaction
    for each missed due date, then move next_date on to today or later.

    - Items due today are left alone, so their reminder still shows; they are
      added the next day, dated on their due date.
    - Several missed periods (e.g. the server was off for two months) each get
      their own transaction.
    - Items with an unknown frequency are left alone.
    - Rows are locked while being processed (MySQL SELECT ... FOR UPDATE SKIP
      LOCKED), so two backend copies sharing one database can't add the same
      bill twice. SQLite ignores the lock.

    Returns the new transactions. Does not commit."""
    today = today or date.today()
    posted = []
    items = db.execute(
        select(RecurringTransaction)
        .where(
            RecurringTransaction.active.is_(True),
            RecurringTransaction.next_date.is_not(None),
            RecurringTransaction.next_date < today,
        )
        .with_for_update(skip_locked=True)
    ).scalars()
    for r in items:
        if next_occurrence(r.next_date, r.frequency) is None:
            continue  # unknown frequency: leave it for a human to fix
        due = r.next_date
        while due < today:
            tx = Transaction(
                user_id=r.user_id,
                category_id=r.category_id,
                transaction_date=due,
                description=r.description,
                amount=r.amount,
                transaction_type=r.transaction_type,
                # Same rule as POST /transactions/: the user picked this category
                # when they set up the bill.
                category_source="user" if r.category_id is not None else None,
            )
            db.add(tx)
            posted.append(tx)
            due = next_occurrence(due, r.frequency, r.anchor_day)
        r.next_date = due
    return posted


def check_bills(db: Session, today: date | None = None) -> int:
    """Add transactions for overdue items and roll them forward, then add a
    'bill_due' reminder for each active recurring item whose next_date is within
    alert_days. Never adds two reminders for the same item + due date. Added
    expenses are checked against their budget afterwards.
    Returns how many reminders were added."""
    today = today or date.today()
    posted = advance_past_due(db, today)
    db.flush()  # so the query below sees the new next_date values
    added = 0
    items = db.execute(
        select(RecurringTransaction).where(
            RecurringTransaction.active.is_(True),
            RecurringTransaction.next_date.is_not(None),
            RecurringTransaction.next_date >= today,
        )
    ).scalars()
    for r in items:
        days = r.alert_days if r.alert_days is not None else 3
        if r.next_date - today > timedelta(days=days):
            continue  # not inside the window yet
        exists = db.execute(
            select(Reminder.id)
            .where(
                Reminder.type == "bill_due",
                Reminder.ref_id == r.id,
                Reminder.due_date == r.next_date,
            )
            .limit(1)
        ).first()
        if exists:
            continue
        name = r.description or "Bill"
        db.add(
            Reminder(
                user_id=r.user_id,
                type="bill_due",
                ref_id=r.id,
                due_date=r.next_date,
                message=f"{name} ${r.amount:,.2f} is due on {r.next_date:%d %b}",
            )
        )
        added += 1
    db.commit()
    # check_budget commits on its own, so run it only after the main commit.
    for tx in posted:
        check_budget(db, tx)
    return added


def check_budget(db: Session, tx: Transaction) -> None:
    """After an expense is saved, warn once if its budget has passed warn_at_percent."""
    if tx.transaction_type != "expense" or tx.category_id is None:
        return
    tx_day = tx.transaction_date
    budget = db.execute(
        select(Budget)
        .where(
            Budget.user_id == tx.user_id,
            Budget.category_id == tx.category_id,
            Budget.start_date <= tx_day,
            Budget.end_date >= tx_day,
        )
        .limit(1)
    ).scalar_one_or_none()
    if budget is None or budget.warn_at_percent is None or budget.alert_sent:
        return
    spent = db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == budget.user_id,
            Transaction.category_id == budget.category_id,
            Transaction.transaction_type == "expense",
            Transaction.transaction_date >= budget.start_date,
            Transaction.transaction_date <= budget.end_date,
        )
    ).scalar_one()
    limit = budget.amount * Decimal(budget.warn_at_percent) / 100
    if Decimal(spent) < limit:
        return
    pct = int(Decimal(spent) / budget.amount * 100)
    db.add(
        Reminder(
            user_id=budget.user_id,
            type="budget",
            ref_id=budget.id,
            due_date=budget.end_date,
            message=f"You've used {pct}% of your budget (${spent:,.2f} of ${budget.amount:,.2f})",
        )
    )
    budget.alert_sent = True
    db.commit()
