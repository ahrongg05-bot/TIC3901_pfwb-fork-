from fastapi import APIRouter, HTTPException

from ml.src.train_forecast import get_forecast

router = APIRouter(prefix="/forecast", tags=["forecast"])


@router.get("/")
def get_spending_forecast():
    try:
        return get_forecast()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate forecast: {e!s}",
        ) from e
