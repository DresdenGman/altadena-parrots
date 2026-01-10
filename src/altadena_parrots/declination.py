"""Magnetic -> true bearings with the NOAA/NGA World Magnetic Model (WMM2025).

A hand compass points to magnetic north. In Pasadena the field points roughly
11 degrees EAST of true north, so a compass reading of 0 deg is really ~11 deg
true. With declination D positive to the east:

    true_bearing = (magnetic_bearing + D) mod 360

We compute D for each vantage point and date from the official WMM2025
coefficients (shipped with `pygeomag`) instead of hard-coding a single value,
because D changes with place (~0.1 deg across the study area) and with time
(secular variation, about -0.1 deg/yr here).
"""
from __future__ import annotations

import datetime as dt
from functools import lru_cache

from pygeomag import GeoMag


@lru_cache(maxsize=2)
def _model(high_res: bool) -> GeoMag:
    if high_res:
        return GeoMag(coefficients_file="wmm/WMMHR_2025.COF", high_resolution=True)
    return GeoMag(coefficients_file="wmm/WMM_2025.COF")


def decimal_year(d: dt.date | dt.datetime) -> float:
    if isinstance(d, dt.datetime):
        d = d.date()
    start = dt.date(d.year, 1, 1)
    days = (dt.date(d.year + 1, 1, 1) - start).days
    return d.year + (d - start).days / days


def declination_deg(lat: float, lon: float, when: dt.date | dt.datetime | float,
                    alt_m: float = 0.0, high_res: bool = False) -> float:
    """Magnetic declination in degrees (east positive) from WMM2025.

    `alt_m` is height above the WGS84 ellipsoid in metres (street level in
    Pasadena is ~250 m; the effect on D is negligible). WMM2025 is valid
    2025.0-2030.0; outside that window we refuse rather than extrapolate.
    """
    t = when if isinstance(when, float) else decimal_year(when)
    r = _model(high_res).calculate(glat=lat, glon=lon, alt=alt_m / 1000.0, time=t)
    return float(r.d)


def magnetic_to_true(bearing_mag_deg: float, declination: float) -> float:
    """Convert a magnetic bearing to a true bearing (degrees, [0, 360))."""
    return (bearing_mag_deg + declination) % 360.0
