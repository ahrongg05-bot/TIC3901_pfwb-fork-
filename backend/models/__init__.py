# Import every model here so that:
# 1. All classes are registered on Base before relationships ("User", "Budget", ...) are resolved.
# 2. Alembic sees every table when env.py does `from backend.models import *` / imports Base.
from backend.models.user import User
from backend.models.category import Category
from backend.models.transaction import Transaction
from backend.models.recurring_transaction import RecurringTransaction
from backend.models.analysis_result import AnalysisResult
from backend.models.budget import Budget

__all__ = [
    "User",
    "Category",
    "Transaction",
    "RecurringTransaction",
    "AnalysisResult",
    "Budget",
]