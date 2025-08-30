from fastapi import Header, Query, HTTPException, Request
from typing import Optional

API_KEYS = {
    "demo-free": {"tier": "free"},
    "demo-pro": {"tier": "pro"},
    "demo-poc": {"tier": "poc"},
}

def require_key(request: Request, x_api_key: Optional[str] = Header(default=None), api_key: Optional[str] = Query(default=None)):
    key = x_api_key or api_key
    if not key or key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")
    key_info = {"api_key": key, **API_KEYS[key]}
    request.state.key_info = key_info
    return key_info
