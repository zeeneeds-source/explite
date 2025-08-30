from fastapi import Request, HTTPException
from datetime import datetime
from typing import Dict, Any

USAGE: Dict[str, Dict[str, Any]] = {}

TIER_LIMITS = {
    "free": {"daily": 500, "monthly": 2000},
    "pro": {"daily": 5000, "monthly": 50000},
    "poc": {"daily": 20000, "monthly": 1000000},
    "enterprise": {"daily": None, "monthly": None},
}

def _reset_counters_if_needed(rec: Dict[str, Any]):
    now = datetime.utcnow()
    day_key = now.strftime("%Y-%m-%d")
    month_key = now.strftime("%Y-%m")
    if rec.get("day_key") != day_key:
        rec["day_key"] = day_key
        rec["daily"] = 0
    if rec.get("month_key") != month_key:
        rec["month_key"] = month_key
        rec["monthly"] = 0

def metered(request: Request):
    if not hasattr(request.state, "key_info"):
        return
    key = request.state.key_info["api_key"]
    tier = request.state.key_info["tier"]
    limits = TIER_LIMITS.get(tier, TIER_LIMITS["free"])

    rec = USAGE.setdefault(key, {"daily": 0, "monthly": 0, "day_key": None, "month_key": None})
    _reset_counters_if_needed(rec)

    rec["daily"] += 1
    rec["monthly"] += 1

    if limits["daily"] is not None and rec["daily"] > limits["daily"]:
        raise HTTPException(status_code=429, detail="Daily API limit exceeded")
    if limits["monthly"] is not None and rec["monthly"] > limits["monthly"]:
        raise HTTPException(status_code=429, detail="Monthly API limit exceeded")

def get_usage(key: str):
    rec = USAGE.setdefault(key, {"daily": 0, "monthly": 0, "day_key": None, "month_key": None})
    _reset_counters_if_needed(rec)
    return {
        "daily": rec["daily"],
        "monthly": rec["monthly"],
        "day_key": rec["day_key"],
        "month_key": rec["month_key"],
    }
