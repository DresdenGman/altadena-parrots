"""Read the observer's own field sheets and turn them into true bearings.

Nothing here invents data: if `observations.csv` is empty or has too few
usable rows, `usable_evenings` returns an empty dict and the caller says so.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import pandas as pd

from .declination import declination_deg, magnetic_to_true
from .triangulate import Bearing

REQUIRED = ["obs_id", "date_local", "time_local", "vantage_id", "lat", "lon", "bearing_mag_deg"]
DEFAULT_ERR_DEG = 5.0


def load_observations(path: Path) -> pd.DataFrame:
    """Rows with a readable magnetic bearing and a position, plus the WMM2025
    declination for that place and date and the resulting true bearing."""
    df = pd.read_csv(path, dtype={"vantage_id": str, "obs_id": str})
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name} lacks columns: {', '.join(missing)}")
    df = df.dropna(subset=["date_local", "vantage_id", "lat", "lon", "bearing_mag_deg"]).copy()
    if df.empty:
        return df.assign(declination_deg=[], bearing_true_deg=[], sigma_deg=[])
    df["date_local"] = pd.to_datetime(df["date_local"]).dt.date
    bad = ~df["bearing_mag_deg"].between(0, 360)
    if bad.any():
        raise ValueError(f"bearing_mag_deg outside 0-360 in rows: {df.loc[bad, 'obs_id'].tolist()}")
    df["declination_deg"] = [declination_deg(a, o, d) for a, o, d in zip(df.lat, df.lon, df.date_local)]
    df["bearing_true_deg"] = [magnetic_to_true(m, D) for m, D in zip(df.bearing_mag_deg, df.declination_deg)]
    err = df["bearing_err_deg"] if "bearing_err_deg" in df.columns else pd.Series(index=df.index, dtype=float)
    df["sigma_deg"] = err.fillna(DEFAULT_ERR_DEG).clip(lower=1.0)
    return df


def usable_evenings(df: pd.DataFrame, min_vantages: int = 2, pool: bool = False) -> dict:
    """Evenings with bearings from at least `min_vantages` different spots.

    With `pool=True` all rows count as one sample keyed "first to last date".
    That is for one observer who visits a different spot each evening, and it
    is only valid if the birds used the same roost on every one of those
    evenings; the caller must say so wherever the result is shown.
    """
    out: dict = {}
    if df.empty:
        return out
    if pool:
        groups = [(f"{min(df.date_local)} to {max(df.date_local)}", df)]
    else:
        groups = list(df.groupby("date_local"))
    for key, g in groups:
        if g["vantage_id"].nunique() < min_vantages:
            continue
        out[key] = [Bearing(r.lat, r.lon, float(r.bearing_true_deg), float(r.sigma_deg), 1.0,
                            f"{r.vantage_id} {r.date_local} {r.time_local}") for r in g.itertuples()]
    return out
