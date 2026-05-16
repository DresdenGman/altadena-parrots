"""Load and harmonise the public parrot records (eBird via GBIF, iNaturalist).

Conventions
-----------
* Times are local Pacific time. eBird's `eventTime` is the *checklist start*
  time; a dusk roost count usually starts 10-60 min before sunset.
* `rel_sunset_min` = record time minus local sunset (negative = before sunset),
  sunset computed for the record's own coordinates and date (astral, NOAA
  solar algorithm, apparent sunset with refraction).
* No observer identity is loaded or written anywhere.
"""
from __future__ import annotations

import datetime as dt
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from astral import Observer
from astral.sun import sun

TZ = ZoneInfo("America/Los_Angeles")
EBIRD_EOD = "4fa7b334-ce0d-4e88-aaae-2e0c138d049e"
INAT_RG_GBIF = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"
FIRE_START = pd.Timestamp("2025-01-07 18:18", tz=TZ)   # CAL FIRE incident start
FIRE_DATE = pd.Timestamp("2025-01-08")                  # first full post-ignition day


@lru_cache(maxsize=None)
def _sunset(date: dt.date, lat2: float, lon2: float) -> dt.datetime:
    return sun(Observer(latitude=lat2, longitude=lon2), date=date, tzinfo=TZ)["sunset"]


def sunset_local(date: dt.date, lat: float, lon: float) -> dt.datetime:
    # 0.01 deg rounding changes sunset by < 3 s; it lets us cache.
    return _sunset(date, round(lat, 2), round(lon, 2))


def roost_season(ts: pd.Series) -> pd.Series:
    """Communal roosts swell from late summer to late winter. Label Sep-Mar as
    one season named by its autumn year, e.g. 2024-09..2025-03 -> '2024-25'.
    Apr-Aug (breeding, dispersed) -> ''."""
    y, m = ts.dt.year, ts.dt.month
    start = np.where(m >= 9, y, np.where(m <= 3, y - 1, -1))
    return pd.Series([f"{s}-{str(s + 1)[-2:]}" if s > 0 else "" for s in start], index=ts.index)


def load_ebird(raw: Path) -> pd.DataFrame:
    g = pd.read_csv(raw / "gbif_psittaciformes.csv", low_memory=False)
    e = g[g.datasetKey == EBIRD_EOD].copy()
    e = e[e.occurrenceStatus.fillna("PRESENT").isin(["PRESENT", "DETECTED"])]
    e["date"] = pd.to_datetime(e.eventDate.str[:10], errors="coerce")
    e = e.dropna(subset=["date", "decimalLatitude", "decimalLongitude"])
    e = e.rename(columns={"decimalLatitude": "lat", "decimalLongitude": "lon",
                          "individualCount": "count"})
    e["genus"] = e.species.fillna("").str.split().str[0]
    e["source"] = "eBird (GBIF EOD)"
    e["rel_sunset_min"] = _rel_sunset(e, "eventTime")
    e["season"] = roost_season(e.date)
    e["period"] = np.where(e.date >= FIRE_DATE, "post", "pre")
    cols = ["gbifID", "source", "date", "eventTime", "lat", "lon", "coordinateUncertaintyInMeters",
            "species", "genus", "count", "rel_sunset_min", "season", "period", "eventID"]
    return e[cols].reset_index(drop=True)


def load_inat(raw: Path, max_acc_m: float = 1000.0) -> pd.DataFrame:
    i = pd.read_csv(raw / "inat_psittaciformes.csv")
    i = i[(i.captive != True) & (i.obscured != True)]  # noqa: E712
    i = i[i.quality_grade.isin(["research", "needs_id"])]
    acc = pd.to_numeric(i.positional_accuracy_m, errors="coerce")
    i = i[acc.isna() | (acc <= max_acc_m)].copy()
    i["date"] = pd.to_datetime(i.observed_on, errors="coerce")
    i = i.dropna(subset=["date", "lat", "lon"])
    t = pd.to_datetime(i.time_observed_at, errors="coerce", utc=True).dt.tz_convert(TZ)
    i["eventTime"] = t.dt.strftime("%H:%M")
    i.loc[t.isna(), "eventTime"] = np.nan
    i["genus"] = i.taxon_name.fillna("").str.split().str[0]
    i["species"] = np.where(i.taxon_rank == "species", i.taxon_name, "")
    i["source"] = "iNaturalist"
    i["count"] = np.nan
    i["rel_sunset_min"] = _rel_sunset(i, "eventTime")
    i["season"] = roost_season(i.date)
    i["period"] = np.where(i.date >= FIRE_DATE, "post", "pre")
    cols = ["inat_id", "source", "date", "eventTime", "lat", "lon", "positional_accuracy_m",
            "species", "genus", "count", "rel_sunset_min", "season", "period", "quality_grade"]
    return i[cols].reset_index(drop=True)


def _rel_sunset(df: pd.DataFrame, tcol: str) -> pd.Series:
    out = np.full(len(df), np.nan)
    for k, (d, t, la, lo) in enumerate(zip(df.date, df[tcol], df.lat, df.lon)):
        if not isinstance(t, str) or ":" not in t:
            continue
        hh, mm = (int(x) for x in t.split(":")[:2])
        local = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=TZ)
        out[k] = (local - sunset_local(d.date(), la, lo)).total_seconds() / 60.0
    return pd.Series(out, index=df.index)


def haversine_m(lat1, lon1, lat2, lon2):
    R = 6_371_008.8
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dl = p2 - p1, np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))
