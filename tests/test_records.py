"""Checks of the small helpers in records.py against known reference values."""
import datetime as dt

import pandas as pd
import pytest

from altadena_parrots.records import haversine_m, roost_season, sunset_local


def test_haversine_one_degree_latitude():
    # one degree of latitude on a 6371 km sphere is ~111.2 km
    assert haversine_m(34.0, -118.0, 35.0, -118.0) == pytest.approx(111_195, rel=1e-3)


def test_roost_season_labels():
    s = roost_season(pd.Series(pd.to_datetime(["2024-09-01", "2025-01-15", "2025-03-31", "2025-06-01"])))
    assert list(s) == ["2024-25", "2024-25", "2024-25", ""]


def test_pasadena_winter_solstice_sunset():
    # NOAA solar calculator: Pasadena sunset on 2025-12-21 is about 16:48 PST
    t = sunset_local(dt.date(2025, 12, 21), 34.1478, -118.1445)
    assert abs((t.hour * 60 + t.minute) - (16 * 60 + 48)) <= 3
