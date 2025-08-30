from fastapi import APIRouter, Depends, Body, HTTPException
from ..services.auth import require_key
from ..services.metering import metered
from ..services import query as Q
from datetime import datetime

router = APIRouter(tags=["mcp"])

SCHEMA = {
  "tools":[
    {"name":"busyness_at_point",
     "args":{"type":"object","properties":{
       "lat":{"type":"number"},"lon":{"type":"number"},
       "at":{"type":"string","format":"date-time"}},"required":["lat","lon","at"]}},
    {"name":"flows_for_poi",
     "args":{"type":"object","properties":{
       "poi_id":{"type":"string"},
       "direction":{"type":"string","enum":["inbound","outbound"]},
       "window":{"type":"string"}},"required":["poi_id","direction","window"]}},
    {"name":"forecast_for_point",
     "args":{"type":"object","properties":{
       "lat":{"type":"number"},"lon":{"type":"number"},
       "horizon_h":{"type":"integer","minimum":1,"maximum":168}},
       "required":["lat","lon"]}},
    {"name":"search_poi",
     "args":{"type":"object","properties":{
       "q":{"type":"string"},
       "lat":{"type":"number"},
       "lon":{"type":"number"},
       "radius_m":{"type":"integer"},
       "limit":{"type":"integer"}},
       "required":["q"]}}
  ]
}

@router.get("/mcp/schema")
def schema(_auth = Depends(require_key), _meter = Depends(metered)):
    return SCHEMA

@router.post("/mcp/tools/invoke")
def invoke(payload: dict = Body(...), _auth = Depends(require_key), _meter = Depends(metered)):
    tool = payload.get("tool")
    args = payload.get("arguments", {})
    if tool == "busyness_at_point":
        try:
            at = args["at"]
            dt = datetime.fromisoformat(at.replace("Z","").replace("z",""))
            return Q.busyness_at_point(float(args["lat"]), float(args["lon"]), dt)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid arguments for busyness_at_point: {e}")
    elif tool == "flows_for_poi":
        return Q.flows_for_poi(args["poi_id"], args.get("direction","inbound"), args.get("window",""))
    elif tool == "forecast_for_point":
        return Q.forecast_for_point(float(args["lat"]), float(args["lon"]), int(args.get("horizon_h", 168)))
    elif tool == "search_poi":
        return {"results": Q.search_poi(args.get("q",""), args.get("lat"), args.get("lon"), int(args.get("radius_m", 2500)), int(args.get("limit", 20)))}
    else:
        raise HTTPException(status_code=400, detail=f"Unknown tool '{tool}'")
