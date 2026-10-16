from pathlib import Path
import sys

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/forecast", tags=["forecast"])

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.src.train_forecast import get_forecast


@router.get("/")
def get_spending_forecast():
    try:
        return get_forecast()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate forecast: {str(e)}"
        )