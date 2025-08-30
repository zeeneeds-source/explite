from datetime import datetime
from typing import Dict, Any, Tuple
from .query import busyness_at_point
from ..utils.h3wrap import polyfill_bbox, cell_to_boundary, cell_to_latlng

def busyness_hexes(bbox: Tuple[float, float, float, float], res: int, at: datetime) -> Dict[str, Any]:
    cells = list(polyfill_bbox(bbox, res))
    features = []
    for cell in cells:
        lat, lon = cell_to_latlng(cell)
        score = busyness_at_point(lat, lon, at)["score_0_100"]
        # boundary returns [(lat, lon)], but GeoJSON needs [lon, lat]
        boundary = cell_to_boundary(cell)
        coords = [[lng, lat] for (lat, lng) in boundary] + [[boundary[0][1], boundary[0][0]]]
        feat = {
            "type": "Feature",
            "properties": {"h3": cell, "score": score},
            "geometry": {"type": "Polygon", "coordinates": [coords]}
        }
        features.append(feat)
    return {"type": "FeatureCollection", "features": features}
