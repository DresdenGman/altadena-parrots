"""Triangulation tests on SYNTHETIC geometry only.

Nothing here is a field observation. Each case places a made-up "roost" at a
known point, computes the exact bearings that observers at made-up positions
would see, optionally perturbs them, and checks that the solvers recover the
known point. These are software tests, not data.
"""
import math

import numpy as np
import pytest
from pyproj import Geod
from shapely.geometry import Point

from altadena_parrots import (Bearing, hpd_polygon, intersect_pairs, least_squares_fix,
                              likelihood_surface, wedge, wedge_overlap)

GEOD = Geod(ellps="WGS84")
SYNTH_ROOST = (34.1600, -118.1300)          # synthetic target (lat, lon)
SYNTH_OBS = [(34.1850, -118.1550), (34.1450, -118.1650),
             (34.1350, -118.1100), (34.1800, -118.1000)]


def true_bearing(obs, tgt):
    az, _, _ = GEOD.inv(obs[1], obs[0], tgt[1], tgt[0])
    return az % 360.0


def synth_bearings(noise=None, sigma=5.0):
    bs = []
    for k, o in enumerate(SYNTH_OBS):
        b = true_bearing(o, SYNTH_ROOST) + (noise[k] if noise is not None else 0.0)
        bs.append(Bearing(o[0], o[1], b % 360.0, sigma_deg=sigma, label=f"synthetic-{k}"))
    return bs


def dist_m(a, b):
    return GEOD.inv(a[1], a[0], b[1], b[0])[2]


def test_wedge_contains_target_and_has_right_width():
    b = synth_bearings()[0]
    w = wedge(b, half_width_deg=5.0, max_range_m=8000)
    assert w.contains(Point(SYNTH_ROOST[1], SYNTH_ROOST[0]))
    off = GEOD.fwd(b.lon, b.lat, b.bearing_true + 7.0, 2000)
    assert not w.contains(Point(off[0], off[1]))


def test_exact_bearings_intersect_at_target():
    hits = intersect_pairs(synth_bearings())
    assert len(hits) == 6
    for lat, lon, *_ in hits:
        assert dist_m((lat, lon), SYNTH_ROOST) < 5.0


def test_least_squares_exact_and_noisy():
    fix = least_squares_fix(synth_bearings())
    assert dist_m((fix["lat"], fix["lon"]), SYNTH_ROOST) < 2.0
    assert fix["all_in_front"]
    rng = np.random.default_rng(42)
    errs = []
    for _ in range(200):
        fix = least_squares_fix(synth_bearings(noise=rng.normal(0, 5, 4)))
        errs.append(dist_m((fix["lat"], fix["lon"]), SYNTH_ROOST))
    # +/-5 deg at 2-3 km ranges -> errors of a couple hundred metres
    assert np.median(errs) < 300


def test_behind_observer_crossings_are_dropped():
    o1, o2 = (34.15, -118.15), (34.15, -118.10)
    bs = [Bearing(*o1, 270.0), Bearing(*o2, 300.0)]  # rays diverge westward
    assert intersect_pairs(bs) == []


def test_parallel_bearings_raise():
    bs = [Bearing(34.15, -118.15, 0.0), Bearing(34.15, -118.10, 0.0)]
    with pytest.raises(ValueError):
        least_squares_fix(bs)


def test_wedge_overlap_max_region_contains_target():
    X, Y, C, kmax, poly = wedge_overlap(synth_bearings(), res_m=40.0)
    assert kmax == 4
    assert poly.contains(Point(SYNTH_ROOST[1], SYNTH_ROOST[0]))


def test_hpd_coverage_on_synthetic_noise():
    """The 90 % HPD region should contain the synthetic target in roughly
    90 % of noisy replicates (a calibration check, not a proof)."""
    rng = np.random.default_rng(7)
    hits, n = 0, 40
    for _ in range(n):
        X, Y, P = likelihood_surface(synth_bearings(noise=rng.normal(0, 5, 4)),
                                     res_m=50.0, outlier_p=0.0)
        poly, _ = hpd_polygon(X, Y, P, mass=0.9, res_m=50.0)
        hits += poly.contains(Point(SYNTH_ROOST[1], SYNTH_ROOST[0]))
    assert hits / n >= 0.75


def test_outlier_floor_survives_one_bad_bearing():
    bs = synth_bearings()
    bad = Bearing(bs[0].lat, bs[0].lon, (bs[0].bearing_true + 60) % 360, label="synthetic-outlier")
    X, Y, P = likelihood_surface(bs[1:] + [bad], res_m=50.0, outlier_p=0.1)
    i = np.unravel_index(np.argmax(P), P.shape)
    from altadena_parrots.triangulate import _tx
    _, inv = _tx()
    lon, lat = inv.transform(X[i], Y[i])
    assert dist_m((lat, lon), SYNTH_ROOST) < 400
