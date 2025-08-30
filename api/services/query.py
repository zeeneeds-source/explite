from datetime import datetime, timedelta
from typing import List, Dict, Any
import math, csv
from pathlib import Path
from ..utils.geo import haversine_m

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

_POIS: List[Dict[str, Any]] = []
with open(DATA_DIR / "poi.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        row["lat"] = float(row["lat"]); row["lon"] = float(row["lon"])
        _POIS.append(row)

_FLOWS: List[Dict[str, Any]] = []
with open(DATA_DIR / "flows.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        row["weight"] = int(row["weight"])
        _FLOWS.append(row)

def search_poi(q: str, lat: float = None, lon: float = None, radius_m: int = 2500, limit: int = 20) -> List[Dict[str, Any]]:
    ql = (q or "").strip().lower()
    results = []
    for poi in _POIS:
        if ql in poi["name"].lower() or ql in poi["category"].lower():
            if lat is not None and lon is not None:
                d = haversine_m(lat, lon, poi["lat"], poi["lon"])
                if d > radius_m: continue
                poi = {**poi, "distance_m": int(d)}
            results.append(poi)
    results.sort(key=lambda r: (r.get("distance_m", 0), r["name"]))
    return results[:limit]

def _tod_factor(dt: datetime) -> float:
    h = dt.hour + dt.minute/60.0
    peak = 15.0; sigma = 4.0
    val = math.exp(-((h - peak)**2) / (2 * sigma**2))
    return 0.1 + 0.9 * val

def _dow_factor(dt: datetime) -> float:
    dow = dt.weekday()
    return 1.2 if dow in (5,6) else 1.0

def busyness_at_point(lat: float, lon: float, at: datetime) -> Dict[str, Any]:
    clat, clon = 51.5072, -0.1276
    d = haversine_m(lat, lon, clat, clon)
    centrality = max(0.3, 1.0 - min(d, 15000) / 15000)
    score = 100.0 * centrality * _tod_factor(at) * _dow_factor(at)
    score = max(0, min(100, int(round(score))))
    context = {"weekday": at.strftime("%A"), "hour_local": at.strftime("%H:00"), "centrality_hint": round(centrality,2)}
    return {"lat": lat, "lon": lon, "at": at.isoformat()+"Z", "score_0_100": score, "percentile_city": round(score/100.0,2), "context": context}

def flows_for_poi(poi_id: str, direction: str, window: str) -> Dict[str, Any]:
    rows = [r for r in _FLOWS if r["poi_id"] == poi_id and r["direction"] == direction]
    rows.sort(key=lambda r: -r["weight"])
    top = [{"origin_area": r["origin_area"], "weight": r["weight"]} for r in rows[:10]]
    coverage = sum(r["weight"] for r in rows[:10]) / max(1, sum(r["weight"] for r in rows))
    return {"poi_id": poi_id, "direction": direction, "window": window, "top_flows": top, "coverage_pct": round(coverage,2)}

def forecast_for_point(lat: float, lon: float, horizon_h: int = 168) -> Dict[str, Any]:
    horizon_h = max(1, min(horizon_h, 168))
    start = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    series = []
    for i in range(horizon_h):
        t = start + timedelta(hours=i)
        base = busyness_at_point(lat, lon, t)["score_0_100"]
        lo = max(0, base - 8); hi = min(100, base + 8)
        series.append({"dt": t.isoformat()+"Z", "pred": base, "lo": lo, "hi": hi})
    dow = [0]*7; hour = [0]*24
    for i, entry in enumerate(series):
        dt = start + timedelta(hours=i)
        dow[dt.weekday()] += entry["pred"]; hour[dt.hour] += entry["pred"]
    return {"lat": lat, "lon": lon, "horizon_h": horizon_h, "series": series, "seasonality": {"dow": dow, "hour": hour}}
