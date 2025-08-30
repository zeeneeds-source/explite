from fastapi import APIRouter, Depends, Query, Request
from ..services.auth import require_key
from ..services.metering import metered
from ..services.query import forecast_for_point

router = APIRouter(tags=["forecast"])

@router.get("/forecast")
def get_forecast(
    request: Request,
    lat: float = Query(...),
    lon: float = Query(...),
    horizon_h: int = Query(168, ge=1, le=168),
    _auth = Depends(require_key),
    _meter = Depends(metered),
):
    return forecast_for_point(lat, lon, horizon_h)
