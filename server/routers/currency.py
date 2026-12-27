from fastapi import APIRouter, HTTPException

from services.currency_service import RatesUnavailable, get_rates

router = APIRouter(prefix="/api/currency", tags=["Currency"])


@router.get("/rates")
async def rates():
    try:
        return await get_rates()
    except RatesUnavailable:
        raise HTTPException(status_code=503, detail="Exchange rates are unavailable")
