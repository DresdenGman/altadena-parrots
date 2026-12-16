"""SYNTHETIC test data only: the rows below are made up to exercise the code
paths. They are not observations and never leave this file."""
import datetime as dt

import pytest

from altadena_parrots.declination import declination_deg
from altadena_parrots.field import load_observations, usable_evenings
from altadena_parrots.triangulate import GEOD, least_squares_fix

HEADER = ("obs_id,date_local,time_local,vantage_id,lat,lon,gps_accuracy_m,bearing_mag_deg,"
          "bearing_err_deg,compass,flock_size_class,flock_size_est,taxon_guess,height,"
          "heading_stable,notes\n")


def test_empty_sheet_gives_no_evenings(tmp_path):
    p = tmp_path / "observations.csv"
    p.write_text(HEADER)
    assert usable_evenings(load_observations(p)) == {}


def test_single_vantage_is_not_enough(tmp_path):
    p = tmp_path / "observations.csv"
    p.write_text(HEADER + "SYN-1,2027-01-09,17:05,V1,34.17,-118.14,5,190,5,baseplate,,,,,,synthetic\n"
                          "SYN-2,2027-01-09,17:08,V1,34.17,-118.14,5,192,5,baseplate,,,,,,synthetic\n")
    assert usable_evenings(load_observations(p)) == {}


def test_magnetic_readings_recover_a_synthetic_target(tmp_path):
    # SYNTHETIC: a made-up target and two made-up observers; magnetic bearings
    # are back-computed with the same WMM model, so the fix must land on it.
    tgt = (34.1478, -118.1433)
    day = dt.date(2027, 1, 9)
    rows = []
    for k, (lat, lon) in enumerate([(34.1681, -118.1363), (34.1538, -118.1645), (34.1261, -118.1449)]):
        az, _, _ = GEOD.inv(lon, lat, tgt[1], tgt[0])
        mag = (az - declination_deg(lat, lon, day)) % 360
        rows.append(f"SYN-{k},{day},17:0{k},V{k},{lat},{lon},5,{mag:.3f},,baseplate,,,,,,synthetic\n")
    p = tmp_path / "observations.csv"
    p.write_text(HEADER + "".join(rows))
    ev = usable_evenings(load_observations(p))
    fix = least_squares_fix(ev[day], center=tgt)
    _, _, d = GEOD.inv(fix["lon"], fix["lat"], tgt[1], tgt[0])
    assert d < 5
    assert all(b.sigma_deg == 5.0 for b in ev[day])  # blank error -> default 5 deg


def test_out_of_range_bearing_rejected(tmp_path):
    p = tmp_path / "observations.csv"
    p.write_text(HEADER + "SYN-1,2027-01-09,17:05,V1,34.17,-118.14,5,400,5,baseplate,,,,,,synthetic\n")
    with pytest.raises(ValueError):
        load_observations(p)


def test_pool_joins_one_spot_per_evening(tmp_path):
    # SYNTHETIC: one made-up observer at a different spot on each of two evenings.
    p = tmp_path / "observations.csv"
    p.write_text(HEADER + "SYN-1,2027-01-09,17:05,V1,34.17,-118.14,5,190,5,baseplate,,,,,,synthetic\n"
                          "SYN-2,2027-01-10,17:06,V5,34.15,-118.16,5,100,5,baseplate,,,,,,synthetic\n")
    df = load_observations(p)
    assert usable_evenings(df) == {}
    ev = usable_evenings(df, pool=True)
    assert list(ev) == ["2027-01-09 to 2027-01-10"]
    assert len(ev["2027-01-09 to 2027-01-10"]) == 2
