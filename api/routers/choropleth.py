from fastapi import APIRouter, Depends, Query, Request, HTTPException
from datetime import datetime
from ..services.auth import require_key
from ..services.metering import metered
from ..services.choropleth import busyness_hexes

router = APIRouter(tags=["choropleth"])

@router.get("/busyness/hexes")
def get_busyness_hexes(
    request: Request,
    bbox: str = Query(..., description="west,south,east,north"),
    res: int = Query(9, ge=4, le=12),
    at: str = Query(..., description="ISO datetime (UTC)"),
    _auth = Depends(require_key),
    _meter = Depends(metered),
):
    try:
        parts = [float(x) for x in bbox.split(",")]
        if len(parts) != 4:
            raise ValueError("bbox must have 4 comma-separated floats")
        west, south, east, north = parts
        if not (west < east and south < north):
            raise ValueError("invalid bbox ordering")
        dt = datetime.fromisoformat(at.replace("Z","").replace("z",""))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid parameters: {e}")
    fc = busyness_hexes((west, south, east, north), res, dt)
    return fc
