# backend/schemas/transaction.py
from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class TransactionOut(BaseModel):
    id: int
    user_id: int
    category_id: int | None
    transaction_date: datetime
    description: str | None
    amount: Decimal
    transaction_type: str
    created_at: datetime

    class Config:
        from_attributes = True  # lets Pydantic read SQLAlchemy attributes directly