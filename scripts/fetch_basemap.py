"""Basemap layers: Census TIGER/Line place boundaries + OpenStreetMap roads,
parks and water inside the study bbox (OSM data (c) OpenStreetMap contributors, ODbL)."""
from __future__ import annotations

import io
import zipfile

import geopandas as gpd
import requests
from shapely.geometry import box

from _common import BBOX, RAW, SESSION, record

TIGER = "https://www2.census.gov/geo/tiger/TIGER2024/PLACE/tl_2024_06_place.zip"
OVERPASS = "https://overpass-api.de/api/interpreter"
OVERPASS_MIRRORS = [OVERPASS, "https://overpass.kumi.systems/api/interpreter",
                    "https://overpass.private.coffee/api/interpreter"]
AOI = box(BBOX["west"], BBOX["south"], BBOX["east"], BBOX["north"])


def tiger_places():
    r = SESSION.get(TIGER, timeout=300)
    r.raise_for_status()
    zpath = RAW / "_tiger.zip"
    zpath.write_bytes(r.content)
    g = gpd.read_file(f"zip://{zpath}").to_crs(4326)
    g = g[g.intersects(AOI)][["GEOID", "NAME", "NAMELSAD", "geometry"]]
    out = RAW / "tiger2024_places_aoi.geojson"
    g.to_file(out, driver="GeoJSON")
    zpath.unlink()
    record(out, "US Census Bureau TIGER/Line 2024 Places (California)", TIGER,
           "Public domain (US Government work)", n_rows=len(g))


def overpass(query: str):
    import time
    last = None
    for attempt in range(3):
        for url in OVERPASS_MIRRORS:
            try:
                r = requests.post(url, data={"data": query}, timeout=600,
                                  headers={"User-Agent": SESSION.headers["User-Agent"]})
                if r.status_code == 200:
                    return r.json()
                last = f"{url}: HTTP {r.status_code}"
            except requests.RequestException as e:  # noqa: PERF203
                last = f"{url}: {e}"
            time.sleep(10)
    raise RuntimeError(f"Overpass failed: {last}")


def to_gdf(js):
    from shapely.geometry import LineString, Polygon
    feats = []
    for el in js["elements"]:
        if el["type"] != "way" or "geometry" not in el:
            continue
        coords = [(p["lon"], p["lat"]) for p in el["geometry"]]
        tags = el.get("tags", {})
        closed = coords[0] == coords[-1] and len(coords) >= 4
        is_area = closed and ("leisure" in tags or "natural" in tags or "landuse" in tags)
        geom = Polygon(coords) if is_area else LineString(coords)
        feats.append({"osm_id": el["id"], "highway": tags.get("highway", ""),
                      "name": tags.get("name", ""), "leisure": tags.get("leisure", ""),
                      "natural": tags.get("natural", ""), "landuse": tags.get("landuse", ""),
                      "geometry": geom})
    return gpd.GeoDataFrame(feats, crs=4326)


def osm_layers():
    b = f"{BBOX['south']},{BBOX['west']},{BBOX['north']},{BBOX['east']}"
    q_roads = f"""[out:json][timeout:300];
way["highway"~"^(motorway|trunk|primary|secondary|tertiary)$"]({b});
out geom;"""
    q_green = f"""[out:json][timeout:300];
(way["leisure"~"^(park|golf_course|nature_reserve)$"]({b});
 way["landuse"~"^(cemetery)$"]({b}););
out geom;"""
    for name, q in [("osm_roads_aoi.geojson", q_roads), ("osm_green_aoi.geojson", q_green)]:
        g = to_gdf(overpass(q))
        out = RAW / name
        g.to_file(out, driver="GeoJSON")
        record(out, "OpenStreetMap via Overpass API", OVERPASS,
               "ODbL 1.0 — (c) OpenStreetMap contributors", notes=q.replace("\n", " "),
               n_rows=len(g))


def osm_landmarks():
    """Named parks, schools, civic buildings: used only to describe where
    clusters fall ("nearest named place"), never as data."""
    b = f"{BBOX['south']},{BBOX['west']},{BBOX['north']},{BBOX['east']}"
    q = f"""[out:json][timeout:300];
(nwr["leisure"="park"]["name"]({b});
 nwr["amenity"~"^(townhall|school|college|university|library|hospital)$"]["name"]({b});
 nwr["tourism"~"^(museum|attraction)$"]["name"]({b}););
out center tags;"""
    js = overpass(q)
    from shapely.geometry import Point
    feats = []
    for el in js["elements"]:
        c = el.get("center") or ({"lat": el["lat"], "lon": el["lon"]} if "lat" in el else None)
        if not c:
            continue
        t = el.get("tags", {})
        kind = t.get("leisure") or t.get("amenity") or t.get("tourism") or ""
        feats.append({"osm_type": el["type"], "osm_id": el["id"], "name": t.get("name", ""),
                      "kind": kind, "geometry": Point(c["lon"], c["lat"])})
    g = gpd.GeoDataFrame(feats, crs=4326)
    out = RAW / "osm_landmarks_aoi.geojson"
    g.to_file(out, driver="GeoJSON")
    record(out, "OpenStreetMap via Overpass API", OVERPASS, "ODbL 1.0 — (c) OpenStreetMap contributors",
           notes=q.replace("\n", " "), n_rows=len(g))


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["tiger", "osm", "landmarks"]
    if "tiger" in which:
        tiger_places()
    if "osm" in which:
        osm_layers()
    if "landmarks" in which:
        osm_landmarks()
