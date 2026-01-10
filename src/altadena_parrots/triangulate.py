"""Bearing-only localisation of a roost from several vantage points.

Every compass sighting is a *wedge*, not a ray: the observer's hand-held
reading error (we default to +/-5 deg) plus the flock's own wandering flight
mean the true roost can be anywhere inside the wedge. Four tools, from crude
to careful:

1. `intersect_pairs`   pairwise ray crossings (what you'd draw with a ruler)
2. `least_squares_fix` the point minimising squared perpendicular distance to
                       all rays (classic Stansfield-style fix), with a
                       front-of-observer check
3. `wedge_overlap`     grid count of how many +/-delta wedges cover each cell;
                       the "loose triangle" = cells covered by the most wedges
4. `likelihood_surface` / `hpd_polygon`: a von Mises bearing-error model with
                       an outlier floor, normalised to a posterior over a grid,
                       and the 50 % / 90 % highest-density regions as polygons

All geometry is done in a local azimuthal-equidistant projection centred on
the study area, so map north equals true north at the centre and distances
are in metres. Wedge edges are drawn along geodesics (pyproj.Geod), so the
small projection distortion at a few km is irrelevant.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

import numpy as np
from pyproj import CRS, Geod, Transformer
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

GEOD = Geod(ellps="WGS84")
CENTER = (34.17, -118.12)  # lat, lon roughly mid Pasadena/Altadena


def local_crs(lat0: float = CENTER[0], lon0: float = CENTER[1]) -> CRS:
    return CRS.from_proj4(f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m +no_defs")


def _tx(lat0=CENTER[0], lon0=CENTER[1]):
    crs = local_crs(lat0, lon0)
    fwd = Transformer.from_crs(4326, crs, always_xy=True)
    inv = Transformer.from_crs(crs, 4326, always_xy=True)
    return fwd, inv


@dataclass(frozen=True)
class Bearing:
    """One sighting: observer position (WGS84) and TRUE bearing of flight."""
    lat: float
    lon: float
    bearing_true: float
    sigma_deg: float = 5.0
    weight: float = 1.0
    label: str = ""


def wedge(b: Bearing, half_width_deg: float | None = None, max_range_m: float = 8000.0,
          n_arc: int = 24) -> Polygon:
    """+/-half_width wedge (WGS84 lon/lat polygon) with geodesic edges."""
    hw = b.sigma_deg if half_width_deg is None else half_width_deg
    pts = [(b.lon, b.lat)]
    for az in np.linspace(b.bearing_true - hw, b.bearing_true + hw, n_arc):
        lon, lat, _ = GEOD.fwd(b.lon, b.lat, az, max_range_m)
        pts.append((lon, lat))
    pts.append((b.lon, b.lat))
    return Polygon(pts)


def _xy_dir(bs, fwd, ref_range_m: float = 3000.0):
    """Observer positions and unit ray directions in the local plane.

    The direction is taken towards the geodesic point `ref_range_m` along the
    bearing, which absorbs the (sub-degree) azimuth distortion of the local
    projection away from its centre.
    """
    xy = np.array([fwd.transform(b.lon, b.lat) for b in bs])
    far = []
    for b in bs:
        lon, lat, _ = GEOD.fwd(b.lon, b.lat, b.bearing_true, ref_range_m)
        far.append(fwd.transform(lon, lat))
    d = np.array(far) - xy
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return xy, d


def intersect_pairs(bs: list[Bearing], center=CENTER, forward_only=True):
    """All pairwise ray intersections as (lat, lon, i, j). Parallel rays and,
    by default, crossings *behind* either observer are dropped."""
    fwd, inv = _tx(*center)
    xy, d = _xy_dir(bs, fwd)
    out = []
    for i, j in itertools.combinations(range(len(bs)), 2):
        A = np.column_stack([d[i], -d[j]])
        if abs(np.linalg.det(A)) < 1e-9:
            continue
        t = np.linalg.solve(A, xy[j] - xy[i])
        if forward_only and (t[0] <= 0 or t[1] <= 0):
            continue
        p = xy[i] + t[0] * d[i]
        lon, lat = inv.transform(*p)
        out.append((lat, lon, i, j))
    return out


def least_squares_fix(bs: list[Bearing], center=CENTER):
    """Point minimising sum_i w_i * dist(p, ray_i)^2 / sigma_i^2.

    Returns dict(lat, lon, x, y, cov_m2, rms_perp_m, all_in_front). The 2x2
    covariance is the usual (sum w n n^T / (sigma r)^2)^-1 approximation with
    the angular error converted to metres at each observer's range.
    """
    if len(bs) < 2:
        raise ValueError("need at least two bearings")
    fwd, inv = _tx(*center)
    xy, d = _xy_dir(bs, fwd)
    n = np.column_stack([d[:, 1], -d[:, 0]])  # unit normals
    w = np.array([b.weight / math.radians(b.sigma_deg) ** 2 for b in bs])
    M = np.zeros((2, 2)); v = np.zeros(2)
    for k in range(len(bs)):
        P = np.outer(n[k], n[k])
        M += w[k] * P; v += w[k] * P @ xy[k]
    ang = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
    spread = max(abs(((a - b + 90) % 180) - 90) for a, b in itertools.combinations(ang, 2))
    if spread < 2.0 or np.linalg.cond(M) > 1e10:
        raise ValueError("bearings are (nearly) parallel (<2 deg apart): no usable fix")
    p = np.linalg.solve(M, v)
    r = np.linalg.norm(p - xy, axis=1)
    # covariance: angular sigma -> lateral sigma r*sigma at each observer
    F = sum(np.outer(n[k], n[k]) * bs[k].weight / (max(r[k], 1.0) * math.radians(bs[k].sigma_deg)) ** 2
            for k in range(len(bs)))
    cov = np.linalg.inv(F)
    perp = np.abs(np.einsum("ij,ij->i", p - xy, n))
    ahead = np.einsum("ij,ij->i", p - xy, d) > 0
    lon, lat = inv.transform(*p)
    return {"lat": lat, "lon": lon, "x": p[0], "y": p[1], "cov_m2": cov,
            "rms_perp_m": float(np.sqrt(np.mean(perp ** 2))), "all_in_front": bool(ahead.all())}


def _grid(bounds_m, res_m):
    x0, y0, x1, y1 = bounds_m
    xs = np.arange(x0 + res_m / 2, x1, res_m)
    ys = np.arange(y0 + res_m / 2, y1, res_m)
    return np.meshgrid(xs, ys)


def _bearing_field(bs, X, Y, fwd):
    """Exact geodesic bearing (deg true) and range (m) from each observer to
    every grid cell centre."""
    inv = Transformer.from_crs(fwd.target_crs, 4326, always_xy=True)
    lon, lat = inv.transform(X, Y)
    out = []
    for b in bs:
        az, _, dist = GEOD.inv(np.full(lon.shape, b.lon), np.full(lat.shape, b.lat), lon, lat)
        out.append((np.asarray(az) % 360.0, np.asarray(dist)))
    return out


def _angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def wedge_overlap(bs, bounds_m=(-8000, -8000, 8000, 8000), res_m=25.0,
                  half_width_deg=None, max_range_m=8000.0, center=CENTER):
    """Count of wedges covering each grid cell. Returns (X, Y, count) with X/Y
    in local metres, plus the max count and its polygon in WGS84."""
    fwd, inv = _tx(*center)
    X, Y = _grid(bounds_m, res_m)
    C = np.zeros_like(X, dtype=int)
    for b, (brg, rng) in zip(bs, _bearing_field(bs, X, Y, fwd)):
        hw = b.sigma_deg if half_width_deg is None else half_width_deg
        C += ((np.abs(_angdiff(brg, b.bearing_true)) <= hw) & (rng <= max_range_m) & (rng > 0)).astype(int)
    kmax = int(C.max())
    poly = _cells_to_polygon(X, Y, C >= kmax, res_m, inv) if kmax > 0 else None
    return X, Y, C, kmax, poly


def likelihood_surface(bs, bounds_m=(-8000, -8000, 8000, 8000), res_m=25.0,
                       outlier_p=0.1, max_range_m=8000.0, center=CENTER):
    """Normalised posterior over the grid (flat prior within `max_range_m`).

    Each bearing error ~ von Mises(kappa = 1/sigma^2), mixed with probability
    `outlier_p` with a uniform bearing (a flock that was not heading home,
    a mis-read compass). Logs are summed, so it handles dozens of sightings.
    """
    fwd, inv = _tx(*center)
    X, Y = _grid(bounds_m, res_m)
    logL = np.zeros_like(X)
    inside = np.ones_like(X, dtype=bool)
    for b, (brg, rng) in zip(bs, _bearing_field(bs, X, Y, fwd)):
        kappa = 1.0 / math.radians(b.sigma_deg) ** 2
        # von Mises density in bearing space (radians), scaled to avoid overflow
        dth = np.radians(_angdiff(brg, b.bearing_true))
        vm = np.exp(kappa * (np.cos(dth) - 1.0)) * math.sqrt(kappa / (2 * math.pi))
        lik = (1 - outlier_p) * vm + outlier_p / (2 * math.pi)
        logL += b.weight * np.log(lik)
        inside &= rng <= max_range_m
    logL[~inside] = -np.inf
    P = np.exp(logL - logL[np.isfinite(logL)].max())
    P /= P.sum()
    return X, Y, P


def hpd_polygon(X, Y, P, mass=0.9, res_m=25.0, center=CENTER):
    """Highest-posterior-density region holding `mass` of the probability,
    as a WGS84 (Multi)Polygon, plus the density threshold used."""
    _, inv = _tx(*center)
    flat = np.sort(P.ravel())[::-1]
    cs = np.cumsum(flat)
    thr = flat[min(np.searchsorted(cs, mass), len(flat) - 1)]
    return _cells_to_polygon(X, Y, P >= thr, res_m, inv), float(thr)


def _cells_to_polygon(X, Y, mask, res_m, inv):
    h = res_m / 2
    cells = [box(x - h, y - h, x + h, y + h) for x, y in zip(X[mask], Y[mask])]
    merged = unary_union(cells)
    def to_ll(poly: Polygon) -> Polygon:
        ext = [inv.transform(x, y) for x, y in poly.exterior.coords]
        holes = [[inv.transform(x, y) for x, y in r.coords] for r in poly.interiors]
        return Polygon(ext, holes)
    if isinstance(merged, Polygon):
        return to_ll(merged)
    return MultiPolygon([to_ll(p) for p in merged.geoms])


def project_point(lat, lon, center=CENTER):
    fwd, _ = _tx(*center)
    return Point(*fwd.transform(lon, lat))
