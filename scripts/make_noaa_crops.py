"""Cut two north-up crops from NOAA's Emergency Response Imagery of 28 January
2025 (public domain, U.S. Government work; Registry of Open Data on AWS,
s3://noaa-eri-pds/2025_California_Fires/20250128a_RGB/). The GeoTIFF tiles are
georeferenced (EPSG:4326, about 7.5 cm per pixel), so each crop is cut by
latitude/longitude, not by eye. Needs rasterio; reads only the needed blocks.

    python scripts/make_noaa_crops.py
"""
from __future__ import annotations

import os

import numpy as np
import rasterio
from PIL import Image
from rasterio.enums import Resampling
from rasterio.merge import merge

from _common import ROOT

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
BASE = "/vsicurl/https://noaa-eri-pds.s3.amazonaws.com/2025_California_Fires/20250128a_RGB/20250128a"
OUT = ROOT / "figures" / "photos"

CROPS = {
    # La Pintoresca Park, Fair Oaks Ave x Washington Blvd (the pre-fire dusk site)
    "noaa_la_pintoresca_2025-01-28.jpg": (
        ["C1180900w341030n", "C1180945w341030n"], (-118.1525, 34.1675, -118.1475, 34.1715), 2.7e-6, 1400),
    # West Altadena just west of N Fair Oaks Ave, about 2 km north of the park
    "noaa_west_altadena_2025-01-28.jpg": (
        ["C1180900w341115n", "C1180945w341115n", "C1180900w341200n", "C1180945w341200n"],
        (-118.1570, 34.1855, -118.1500, 34.1905), 5.4e-6, None),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (tiles, bounds, res, width) in CROPS.items():
        srcs = [rasterio.open(f"{BASE}{t}.tif") for t in tiles]
        arr, _ = merge(srcs, bounds=bounds, res=(res, res), resampling=Resampling.average)
        im = Image.fromarray(np.moveaxis(arr[:3], 0, -1).astype("uint8"))
        if width and im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(OUT / name, quality=85, optimize=True)
        print(name, im.size, bounds)


if __name__ == "__main__":
    main()
