from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.core.database import get_db
from backend.models.transaction import Transaction

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.get("/")
def get_transactions(db: Session = Depends(get_db)):
    return db.execute(select(Transaction)).scalars().all()