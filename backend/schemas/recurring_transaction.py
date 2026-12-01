# backend/schemas/recurring_transaction.py
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.common import Frequency, TransactionType


class RecurringTransactionBase(BaseModel):
    category_id: int | None = None
    description: str | None = Field(default=None, max_length=255)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    transaction_type: TransactionType
    frequency: Frequency
    next_date: date | None = None
    active: bool = True


class RecurringTransactionCreate(RecurringTransactionBase):
    """POST request body."""

    user_id: int  # TEMPORARY until JWT auth, same as TransactionCreate


class RecurringTransactionUpdate(BaseModel):
    """PATCH request body."""

    category_id: int | None = None
    description: str | None = Field(default=None, max_length=255)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    transaction_type: TransactionType | None = None
    frequency: Frequency | None = None
    next_date: date | None = None
    active: bool | None = None


class RecurringTransactionOut(RecurringTransactionBase):
    """GET response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    active: bool | None
    created_at: datetime | None
