from fastapi import APIRouter, Depends, Query, Request, HTTPException
from ..services.auth import require_key
from ..services.metering import metered
from ..services.query import flows_for_poi

router = APIRouter(tags=["flows"])

@router.get("/flows")
def get_flows(
    request: Request,
    poi_id: str = Query(...),
    direction: str = Query("inbound"),
    window: str = Query("2025-08-23/2025-08-30"),
    _auth = Depends(require_key),
    _meter = Depends(metered),
):
    if direction not in ("inbound", "outbound"):
        raise HTTPException(status_code=400, detail="direction must be inbound|outbound")
    return flows_for_poi(poi_id, direction, window)
