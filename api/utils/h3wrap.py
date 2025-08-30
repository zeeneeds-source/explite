# Small wrapper to handle both h3 v3 and v4 API names.
# We only use: polyfill for a bbox polygon, cell_to_boundary / h3_to_geo_boundary, and cell_to_latlng / h3_to_geo
from typing import List, Tuple, Set

def _import_h3():
    try:
        import h3  # v4 top-level
        return h3
    except Exception:
        from h3 import h3 as h3v3  # v3
        return h3v3

h3 = _import_h3()

def _bbox_polygon(bbox: Tuple[float, float, float, float]):
    # bbox = (west, south, east, north); GeoJSON expects [lng, lat]
    w, s, e, n = bbox
    ring = [[w, s], [e, s], [e, n], [w, n], [w, s]]
    return {"type": "Polygon", "coordinates": [ring]}

def polyfill_bbox(bbox: Tuple[float, float, float, float], res: int) -> Set[str]:
    poly = _bbox_polygon(bbox)
    # Try v4 polyfill signature first
    try:
        return set(h3.polyfill(poly, res))
    except Exception:
        try:
            return set(h3.polyfill_geojson(poly, res))
        except Exception:
            # last resort v3: h3.polyfill expects geo_json-like dict
            return set(h3.polyfill(poly, res))

def cell_to_boundary(cell: str) -> List[Tuple[float, float]]:
    # Return list of (lat, lng) pairs
    try:
        return [(pt[0], pt[1]) for pt in h3.cell_to_boundary(cell)]
    except Exception:
        return [(pt[0], pt[1]) for pt in h3.h3_to_geo_boundary(cell)]

def cell_to_latlng(cell: str) -> Tuple[float, float]:
    try:
        lat, lng = h3.cell_to_latlng(cell)
        return (lat, lng)
    except Exception:
        lat, lng = h3.h3_to_geo(cell)
        return (lat, lng)
