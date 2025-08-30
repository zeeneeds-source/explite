from fastapi import APIRouter, Depends, Query, Request
from typing import Optional
from ..services.auth import require_key
from ..services.metering import metered
from ..services.query import search_poi

router = APIRouter(tags=["poi"])

@router.get("/poi/search")
def poi_search(
    request: Request,
    q: str,
    lat: Optional[float] = Query(default=None),
    lon: Optional[float] = Query(default=None),
    radius_m: int = Query(default=2500, ge=100, le=20000),
    limit: int = Query(default=20, ge=1, le=100),
    _auth = Depends(require_key),
    _meter = Depends(metered),
):
    results = search_poi(q, lat=lat, lon=lon, radius_m=radius_m, limit=limit)
    return {"q": q, "count": len(results), "results": results}
