# backend/routers/recurring_transactions.py
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.category import Category
from backend.models.recurring_transaction import RecurringTransaction
from backend.models.user import User
from backend.routers.helpers import (
    apply_updates,
    ensure_exists,
    get_or_404,
    reject_nulls,
)
from backend.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionOut,
    RecurringTransactionUpdate,
)
from backend.services.reminders import anchor_matches_next_date, normalise_anchor

router = APIRouter(prefix="/recurring-transactions", tags=["recurring transactions"])


def reject_mismatched_anchor(db: Session, recurring: RecurringTransaction) -> None:
    """A client-sent anchor_day must agree with next_date. Otherwise the next payment
    follows next_date and every later one follows anchor_day, e.g. 5 Jan then 25 Feb.
    To move a bill to another day, send both next_date and anchor_day.
    Rolls back the unsaved changes before refusing, so nothing half-applied lingers."""
    if not anchor_matches_next_date(recurring):
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=(
                f"anchor_day {recurring.anchor_day} doesn't match next_date "
                f"{recurring.next_date}. Send a next_date on that day of the month."
            ),
        )


@router.post("/", response_model=RecurringTransactionOut, status_code=status.HTTP_201_CREATED)
def create_recurring_transaction(data: RecurringTransactionCreate, db: Session = Depends(get_db)):
    ensure_exists(db, User, data.user_id, "user_id")
    ensure_exists(db, Category, data.category_id, "category_id")

    recurring = RecurringTransaction(**data.model_dump())
    normalise_anchor(recurring, "anchor_day" in data.model_fields_set)
    reject_mismatched_anchor(db, recurring)
    db.add(recurring)
    db.commit()
    db.refresh(recurring)
    return recurring


@router.get("/", response_model=list[RecurringTransactionOut])
def list_recurring_transactions(
    user_id: int | None = None,
    active: bool | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    stmt = select(RecurringTransaction)
    if user_id is not None:
        stmt = stmt.where(RecurringTransaction.user_id == user_id)
    if active is not None:
        stmt = stmt.where(RecurringTransaction.active == active)

    stmt = stmt.order_by(RecurringTransaction.next_date).offset(skip).limit(limit)
    return db.execute(stmt).scalars().all()


@router.get("/{recurring_id}", response_model=RecurringTransactionOut)
def get_recurring_transaction(recurring_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, RecurringTransaction, recurring_id)


@router.patch("/{recurring_id}", response_model=RecurringTransactionOut)
def update_recurring_transaction(
    recurring_id: int, data: RecurringTransactionUpdate, db: Session = Depends(get_db)
):
    recurring = get_or_404(db, RecurringTransaction, recurring_id)
    reject_nulls(data, "amount", "transaction_type", "frequency")
    if "category_id" in data.model_fields_set:
        ensure_exists(db, Category, data.category_id, "category_id")

    before = (recurring.frequency, recurring.next_date)
    apply_updates(recurring, data)
    # Work out the anchor again only if the client set it, or frequency / next_date
    # really changed. An edit form that resends unchanged values must not reset an
    # anchor on the 31st to the 28th while the bill sits on 28 Feb.
    sent_anchor = "anchor_day" in data.model_fields_set
    if sent_anchor or (recurring.frequency, recurring.next_date) != before:
        normalise_anchor(recurring, sent_anchor)
        # Only checked when something anchor-related changed, so an old mismatched
        # row doesn't block unrelated edits like the description.
        reject_mismatched_anchor(db, recurring)
    db.commit()
    db.refresh(recurring)
    return recurring


@router.delete("/{recurring_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recurring_transaction(recurring_id: int, db: Session = Depends(get_db)):
    recurring = get_or_404(db, RecurringTransaction, recurring_id)
    db.delete(recurring)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
