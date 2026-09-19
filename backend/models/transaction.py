from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from backend.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    category = Column(String(50), nullable=True)   # filled in later by the ML categorizer
    description = Column(String(255), nullable=True)    # a description of the transaction e.g. Starbucks drink
    created_at = Column(DateTime(timezone=True), server_default=func.now())