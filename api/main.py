import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from routers import poi, busyness, flows, forecast, billing, mcp, choropleth
from pathlib import Path

app = FastAPI(title="Kogenta Explorer Lite")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    from datetime import datetime, timezone
    return {"ok": True, "service": "kogenta-explorer-lite", "time": datetime.now(timezone.utc).isoformat()}

app.include_router(poi.router, prefix="/api")
app.include_router(busyness.router, prefix="/api")
app.include_router(flows.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")
app.include_router(billing.router, prefix="/api")
app.include_router(mcp.router, prefix="")
app.include_router(choropleth.router, prefix="/api")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
app.mount("/web", StaticFiles(directory=str(WEB_DIR), html=True), name="web")

@app.get("/")
def root():
    return {"message": "Kogenta Explorer Lite running. Open /web for the demo UI or /docs for docs."}
