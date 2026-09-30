# backend/routers/transactions.py
from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.category import Category
from backend.models.transaction import Transaction
from backend.models.user import User
from backend.routers.helpers import apply_updates, ensure_exists, get_or_404, reject_nulls
from backend.schemas.common import TransactionType
from backend.schemas.transaction import TransactionCreate, TransactionOut, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(data: TransactionCreate, db: Session = Depends(get_db)):
    ensure_exists(db, User, data.user_id, "user_id")
    ensure_exists(db, Category, data.category_id, "category_id")

    transaction = Transaction(**data.model_dump())
    if data.category_id is not None:
        transaction.category_source = "user"
    # TODO (services/ml_service.py): if no category was given, have the ML model
    # predict one and set category_id, category_source="ml" and category_confidence.

    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.get("/", response_model=list[TransactionOut])
def list_transactions(
    user_id: int | None = None,
    category_id: int | None = None,
    transaction_type: TransactionType | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    # All filters are optional, e.g. GET /transactions/?user_id=1&transaction_type=expense
    stmt = select(Transaction)
    if user_id is not None:
        stmt = stmt.where(Transaction.user_id == user_id)
    if category_id is not None:
        stmt = stmt.where(Transaction.category_id == category_id)
    if transaction_type is not None:
        stmt = stmt.where(Transaction.transaction_type == transaction_type)
    if start_date is not None:
        stmt = stmt.where(Transaction.transaction_date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Transaction.transaction_date <= end_date)

    stmt = stmt.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit)
    return db.execute(stmt).scalars().all()


@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Transaction, transaction_id)


@router.patch("/{transaction_id}", response_model=TransactionOut)
def update_transaction(
    transaction_id: int, data: TransactionUpdate, db: Session = Depends(get_db)
):
    transaction = get_or_404(db, Transaction, transaction_id)
    reject_nulls(data, "transaction_date", "amount", "transaction_type")
    if "category_id" in data.model_fields_set:
        ensure_exists(db, Category, data.category_id, "category_id")

    changes = apply_updates(transaction, data)

    # A category chosen by the user overrides whatever the ML model predicted.
    if "category_id" in changes:
        transaction.category_source = "user" if changes["category_id"] is not None else None
        transaction.category_confidence = None

    db.commit()
    db.refresh(transaction)
    return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    transaction = get_or_404(db, Transaction, transaction_id)
    db.delete(transaction)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)