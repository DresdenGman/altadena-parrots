"""Eaton Fire (2025) final perimeter from CAL FIRE's California Historic Fire
Perimeters feature service (CC BY). Full-resolution geometry, WGS84 GeoJSON."""
from __future__ import annotations

import json

from _common import RAW, get_json, record

URL = ("https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/"
       "California_Historic_Fire_Perimeters/FeatureServer/0/query")


def main():
    gj = get_json(URL, {"where": "FIRE_NAME='EATON' AND YEAR_=2025", "outFields": "*",
                        "returnGeometry": "true", "outSR": 4326, "f": "geojson"})
    assert len(gj["features"]) == 1, gj
    out = RAW / "eaton_fire_2025_perimeter.geojson"
    out.write_text(json.dumps(gj))
    a = gj["features"][0]["properties"]
    record(out, "CAL FIRE FRAP — California Historic Fire Perimeters (FeatureServer/0)", URL,
           "CC BY 4.0 (State of California / CAL FIRE)",
           notes=f"INC_NUM={a.get('INC_NUM')}, GIS_ACRES={a.get('GIS_ACRES')}, IRWINID={a.get('IRWINID')}")


if __name__ == "__main__":
    main()
