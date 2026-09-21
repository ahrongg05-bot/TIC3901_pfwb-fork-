from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.core.database import get_db
from backend.models.transaction import Transaction
from backend.schemas.transaction import TransactionOut

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.get("/", response_model=list[TransactionOut])
def get_transactions(db: Session = Depends(get_db)):
    return db.execute(select(Transaction)).scalars().all()