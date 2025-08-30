from fastapi import APIRouter, Depends, Query, Request, HTTPException
from datetime import datetime
from ..services.auth import require_key
from ..services.metering import metered
from ..services.query import busyness_at_point

router = APIRouter(tags=["busyness"])

@router.get("/busyness")
def get_busyness(
    request: Request,
    lat: float = Query(...),
    lon: float = Query(...),
    at: str = Query(..., description="ISO datetime (UTC)"),
    _auth = Depends(require_key),
    _meter = Depends(metered),
):
    try:
        dt = datetime.fromisoformat(at.replace("Z","").replace("z",""))
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid 'at' datetime")
    return busyness_at_point(lat, lon, dt)
