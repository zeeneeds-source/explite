from fastapi import APIRouter, Depends, Request
from ..services.auth import require_key
from ..services.metering import get_usage, metered

router = APIRouter(tags=["billing"])

@router.get("/billing/usage")
def billing_usage(request: Request, key = Depends(require_key), _meter = Depends(metered)):
    usage = get_usage(key["api_key"])
    return {"api_key": key["api_key"], "tier": key["tier"], "usage": usage}
