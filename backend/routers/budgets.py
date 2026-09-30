# backend/routers/budgets.py
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.budget import Budget
from backend.models.category import Category
from backend.models.user import User
from backend.routers.helpers import apply_updates, ensure_exists, get_or_404, reject_nulls
from backend.schemas.budget import BudgetCreate, BudgetOut, BudgetUpdate

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("/", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create_budget(data: BudgetCreate, db: Session = Depends(get_db)):
    ensure_exists(db, User, data.user_id, "user_id")
    ensure_exists(db, Category, data.category_id, "category_id")

    budget = Budget(**data.model_dump())
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.get("/", response_model=list[BudgetOut])
def list_budgets(
    user_id: int | None = None,
    category_id: int | None = None,
    active_on: date | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    # active_on=2026-10-15 returns budgets whose date range covers that day.
    stmt = select(Budget)
    if user_id is not None:
        stmt = stmt.where(Budget.user_id == user_id)
    if category_id is not None:
        stmt = stmt.where(Budget.category_id == category_id)
    if active_on is not None:
        stmt = stmt.where(Budget.start_date <= active_on, Budget.end_date >= active_on)

    stmt = stmt.order_by(Budget.start_date.desc()).offset(skip).limit(limit)
    return db.execute(stmt).scalars().all()


@router.get("/{budget_id}", response_model=BudgetOut)
def get_budget(budget_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Budget, budget_id)


@router.patch("/{budget_id}", response_model=BudgetOut)
def update_budget(budget_id: int, data: BudgetUpdate, db: Session = Depends(get_db)):
    budget = get_or_404(db, Budget, budget_id)
    reject_nulls(data, "category_id", "amount", "start_date", "end_date")
    if "category_id" in data.model_fields_set:
        ensure_exists(db, Category, data.category_id, "category_id")

    apply_updates(budget, data)

    # The schema can't check this on a partial update, so check the merged result.
    if budget.end_date < budget.start_date:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="end_date must be on or after start_date",
        )

    db.commit()
    db.refresh(budget)
    return budget


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(budget_id: int, db: Session = Depends(get_db)):
    budget = get_or_404(db, Budget, budget_id)
    db.delete(budget)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)