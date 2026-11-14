"""Animated SVG figures (SMIL, no JavaScript) from the public records in data/.

    python scripts/make_animations.py

GitHub shows SVG files in a README as images, and SMIL animations run inside
them. Each file is self-contained, uses only shapes and text, and loops.

    figures/anim1_roost_shift.svg      dusk counts season by season, 2013-14 to 2025-26
    figures/anim2_cumulative_evenings.svg  evenings with a 100+ count, drawn over time
    figures/anim3_bearings_h1_h0.svg   what each park would read under H1 and H0 (predictions)
    figures/anim4_dusk_clock.svg       when the big counts are made, swept from 2 h before sunset
    figures/anim5_inat_city_hall.svg   iNaturalist evenings near City Hall, month by month
"""
from __future__ import annotations

import sys
from html import escape
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from altadena_parrots.records import FIRE_DATE, haversine_m, load_inat  # noqa: E402

RAW, PRO, FIG = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "figures"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, MUTED, GRID = "#191919", "#666666", "#8c8c8c", "#e6e6e6"
FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"


def f(x):
    return f"{x:.1f}"


class Proj:
    """Equal-distance projection, so screen angles equal compass bearings."""

    def __init__(self, lon0, lon1, lat0, lat1, width, x0=0, y0=0):
        self.k = np.cos(np.radians((lat0 + lat1) / 2))
        self.lon0, self.lat1 = lon0, lat1
        self.s = width / ((lon1 - lon0) * self.k)
        self.h = (lat1 - lat0) * self.s
        self.x0, self.y0 = x0, y0

    def __call__(self, lon, lat):
        return (self.x0 + (np.asarray(lon) - self.lon0) * self.k * self.s,
                self.y0 + (self.lat1 - np.asarray(lat)) * self.s)


def path_from(geom, P, tol=0.0004):
    g = geom.simplify(tol)
    parts = []
    polys = getattr(g, "geoms", [g])
    for p in polys:
        rings = [p.exterior] + list(p.interiors) if hasattr(p, "exterior") else [p]
        for r in rings:
            xs, ys = P(*np.asarray(r.coords).T[:2])
            d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in zip(xs, ys))
            parts.append(d + ("Z" if hasattr(p, "exterior") else ""))
    return " ".join(parts)


def basemap(P, clip_id, bbox):
    from shapely.geometry import box
    fire = gpd.read_file(RAW / "eaton_fire_2025_perimeter.geojson").geometry.iloc[0]
    roads = gpd.read_file(RAW / "osm_roads_aoi.geojson")
    frame = box(*bbox)
    fire = fire.intersection(frame.buffer(0.01))
    out = [f'<g clip-path="url(#{clip_id})">']
    for hws, col, w in [(["primary"], "#e6e6e6", 0.8), (["motorway", "trunk"], "#c9c9c9", 1.6)]:
        sel = roads[roads.highway.isin(hws)].geometry.intersection(frame)
        merged = sel[~sel.is_empty].union_all().simplify(0.0003)
        out.append(f'<path d="{path_from(merged, P, 0.0003)}" fill="none" stroke="{col}" stroke-width="{w}" '
                   'stroke-linejoin="round"/>')
    out.append(f'<path d="{path_from(fire, P)}" fill="url(#hatch)" stroke="{MUTED}" stroke-width="0.8"/>')
    out.append("</g>")
    return "\n".join(out)


def header(w, h, title, sub, extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{FONT}">\n<title>{escape(title)}</title>\n<defs>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="6" height="6" fill="#ececec"/><line x1="0" y1="0" x2="0" y2="6" stroke="#bdbdbd" '
            f'stroke-width="1"/></pattern>{extra_defs}</defs>\n'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n'
            f'<text x="24" y="34" font-size="19" font-weight="bold" fill="{INK}">{escape(title)}</text>\n'
            f'<text x="24" y="56" font-size="12" fill="{INK2}">{escape(sub)}</text>\n')


def frames_opacity(k, n, dur):
    vals = ";".join("1" if j == k else "0" for j in range(n))
    kt = ";".join(f"{j / n:.4f}" for j in range(n))
    return (f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" calcMode="discrete" '
            f'dur="{dur}s" repeatCount="indefinite"/>')


def credit(w, h, text):
    return f'<text x="24" y="{h - 12}" font-size="9.5" fill="{MUTED}">{escape(text)}</text>\n'


EBIRD_CREDIT = "Data: eBird Observation Dataset via GBIF.org (CC BY 4.0); CAL FIRE FRAP; OpenStreetMap contributors (ODbL)."


# --------------------------------------------------------------------------- 1
def anim1(agg, cl):
    W, H = 900, 656
    mapw = 560
    P = Proj(-118.19, -118.04, 34.085, 34.205, mapw, 24, 76)
    seasons = [f"{y}-{str(y + 1)[-2:]}" for y in range(2013, 2026)]
    n = len(seasons) + 2                      # hold the last season for three frames
    step = 1.5
    dur = n * step
    c = cl.set_index("cluster_id")
    out = [header(W, H, "The dusk gathering moved 2.5 km south after the Eaton Fire",
                  "eBird checklists with 100+ Amazona parrots near sunset, one roost season (Sep–Mar) at a time. "
                  "Circle area ∝ birds counted.",
                  f'<clipPath id="mapclip"><rect x="24" y="76" width="{mapw}" height="{f(P.h)}"/></clipPath>')]
    out.append(f'<rect x="24" y="76" width="{mapw}" height="{f(P.h)}" fill="none" stroke="{GRID}"/>')
    out.append(basemap(P, "mapclip", (-118.19, 34.085, -118.04, 34.205)))
    fx, fy = P(-118.105, 34.196)
    out.append(f'<text x="{f(fx)}" y="{f(fy)}" font-size="11" fill="#5c5c5c" text-anchor="middle">Eaton Fire 2025</text>')
    for k, s in enumerate(seasons + [seasons[-1]] * 2):
        d = agg[agg.season == s]
        g = [f'<g opacity="{1 if k == n - 1 else 0}">']  # static fallback: last season
        for r in d.sort_values("count", ascending=False).itertuples():
            x, y = P(r.lon, r.lat)
            rad = 2.5 + 15 * np.sqrt(r.count / 1000)
            col = BLUE if r.period == "pre" else ORANGE
            g.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rad)}" fill="{col}" fill-opacity="0.55" '
                     'stroke="#ffffff" stroke-width="0.6"/>')
        n_old = d[d.cluster_id == "C1"].date.nunique()
        n_new = d[d.cluster_id == "C3"].date.nunique()
        tx = 24 + mapw + 30
        lab = f"Sep {s[:4]} – Mar {int(s[:4]) + 1}" if s != "2025-26" else "Sep – Dec 2025"
        g.append(f'<text x="{tx}" y="120" font-size="30" font-weight="bold" fill="{INK}">{s}</text>')
        g.append(f'<text x="{tx}" y="144" font-size="12" fill="{INK2}">{lab}</text>')
        g.append(f'<text x="{tx}" y="196" font-size="12" fill="{INK2}">evenings with a 100+ count at</text>')
        g.append(f'<rect x="{tx}" y="210" width="6" height="40" fill="{BLUE}"/>'
                 f'<text x="{tx + 16}" y="236" font-size="26" font-weight="bold" fill="{INK}">{n_old}</text>'
                 f'<text x="{tx + 70}" y="226" font-size="11.5" fill="{INK2}">La Pintoresca</text>'
                 f'<text x="{tx + 70}" y="242" font-size="11.5" fill="{INK2}">Park</text>')
        g.append(f'<rect x="{tx}" y="266" width="6" height="40" fill="{ORANGE}"/>'
                 f'<text x="{tx + 16}" y="292" font-size="26" font-weight="bold" fill="{INK}">{n_new}</text>'
                 f'<text x="{tx + 70}" y="282" font-size="11.5" fill="{INK2}">Pasadena</text>'
                 f'<text x="{tx + 70}" y="298" font-size="11.5" fill="{INK2}">City Hall</text>')
        g.append(f'<text x="{tx}" y="336" font-size="11.5" fill="{INK2}">{len(d)} checklists in all</text>')
        if s == "2024-25":
            g.append(f'<text x="{tx}" y="360" font-size="11.5" fill="{INK}">Fire on Jan 7, 2025: orange dots are after it.</text>')
        g.append(frames_opacity(k, n, dur))
        g.append("</g>")
        out.append("\n".join(g))
    for cid, shape in [("C1", "circle"), ("C3", "rect")]:
        x, y = P(c.loc[cid, "lon"], c.loc[cid, "lat"])
        if shape == "circle":
            out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="9" fill="none" stroke="{INK}" stroke-width="1.6"/>')
        else:
            out.append(f'<rect x="{f(x - 8)}" y="{f(y - 8)}" width="16" height="16" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    x1, y1 = P(c.loc["C1", "lon"], c.loc["C1", "lat"])
    x3, y3 = P(c.loc["C3", "lon"], c.loc["C3", "lat"])
    out.append(f'<text x="{f(x1 - 14)}" y="{f(y1 - 8)}" font-size="11" text-anchor="end" fill="{INK}">La Pintoresca Park</text>')
    out.append(f'<text x="{f(x3 + 14)}" y="{f(y3 + 16)}" font-size="11" fill="{INK}">City Hall</text>')
    # timeline
    tx0, tx1, ty = 24 + mapw + 30, W - 30, 430
    out.append(f'<line x1="{tx0}" y1="{ty}" x2="{tx1}" y2="{ty}" stroke="{GRID}" stroke-width="3"/>')
    for j, s in enumerate(seasons):
        x = tx0 + (tx1 - tx0) * j / (len(seasons) - 1)
        out.append(f'<circle cx="{f(x)}" cy="{ty}" r="3" fill="#bdbdbd"/>')
        if j % 3 == 0 or j == len(seasons) - 1:
            out.append(f'<text x="{f(x)}" y="{ty + 20}" font-size="10" fill="{INK2}" text-anchor="middle">{s[:4]}</text>')
    xs = [tx0 + (tx1 - tx0) * min(j, len(seasons) - 1) / (len(seasons) - 1) for j in range(n)]
    kt = ";".join(f"{j / n:.4f}" for j in range(n))
    out.append(f'<circle cx="{f(xs[-1])}" cy="{ty}" r="7" fill="{INK}"><animate attributeName="cx" values="{";".join(f(x) for x in xs)}" '
               f'keyTimes="{kt}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/></circle>')
    out.append(f'<text x="{tx0}" y="490" font-size="11" fill="{INK2}">Blue: before the fire.  Orange: after.</text>')
    out.append(f'<text x="{tx0}" y="508" font-size="11" fill="{INK2}">○ main site before   □ main site after</text>')
    out.append(f'<text x="{tx0}" y="534" font-size="11" fill="{INK2}">eBird data on GBIF end Dec 31, 2025.</text>')
    out.append(credit(W, H, EBIRD_CREDIT))
    out.append("</svg>\n")
    (FIG / "anim1_roost_shift.svg").write_text("\n".join(out))


# --------------------------------------------------------------------------- 2
def anim2(agg):
    W, H = 900, 460
    L, R, T, B = 70, 150, 90, 70
    months = pd.period_range("2013-01", "2025-12", freq="M")
    series = {}
    for cid in ("C1", "C3"):
        d = agg[agg.cluster_id == cid]
        first = d.groupby(d.date.dt.to_period("M")).date.nunique().reindex(months, fill_value=0)
        series[cid] = first.cumsum()
    ymax = 200
    X = lambda i: L + (W - L - R) * i / (len(months) - 1)  # noqa: E731
    Y = lambda v: H - B - (H - T - B) * v / ymax  # noqa: E731
    out = [header(W, H, "Evenings with a 100+ dusk count, added up over time",
                  "La Pintoresca Park stops growing after the Eaton Fire; Pasadena City Hall takes off in autumn 2025.")]
    for v in range(0, ymax + 1, 50):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{f(Y(v))}" y2="{f(Y(v))}" stroke="{GRID}"/>'
                   f'<text x="{L - 8}" y="{f(Y(v) + 4)}" font-size="11" fill="{INK2}" text-anchor="end">{v}</text>')
    for i, m in enumerate(months):
        if m.month == 1 and m.year % 2 == 1:
            out.append(f'<text x="{f(X(i))}" y="{H - B + 20}" font-size="11" fill="{INK2}" text-anchor="middle">{m.year}</text>')
    fi = list(months).index(pd.Period("2025-01", "M"))
    out.append(f'<line x1="{f(X(fi))}" x2="{f(X(fi))}" y1="{T}" y2="{H - B}" stroke="{INK}" stroke-width="1"/>'
               f'<text x="{f(X(fi) - 6)}" y="{T + 12}" font-size="11" text-anchor="end" fill="{INK}">Eaton Fire</text>')
    dur = 10
    for cid, col, name in [("C1", BLUE, "La Pintoresca Park"), ("C3", ORANGE, "Pasadena City Hall")]:
        s = series[cid]
        pts = " L".join(f"{f(X(i))} {f(Y(v))}" for i, v in enumerate(s.values))
        out.append(f'<path d="M{pts}" fill="none" stroke="{col}" stroke-width="2.5" pathLength="1" '
                   'stroke-dasharray="1 1" stroke-dashoffset="0">'
                   f'<animate attributeName="stroke-dashoffset" values="1;0;0" keyTimes="0;0.75;1" dur="{dur}s" '
                   'repeatCount="indefinite"/></path>')
        out.append(f'<g opacity="1"><text x="{f(X(len(months) - 1) + 8)}" y="{f(Y(s.values[-1]) + 4)}" font-size="12" '
                   f'fill="{INK}"><tspan font-weight="bold">{int(s.values[-1])}</tspan> {name}</text>'
                   f'<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.74;0.76;1" dur="{dur}s" '
                   'repeatCount="indefinite"/></g>')
    out.append(f'<text x="{L}" y="{T - 10}" font-size="11" fill="{INK2}">evenings (running total)</text>')
    out.append(credit(W, H, "Data: eBird Observation Dataset via GBIF.org (CC BY 4.0), through Dec 31, 2025."))
    out.append("</svg>\n")
    (FIG / "anim2_cumulative_evenings.svg").write_text("\n".join(out))


# --------------------------------------------------------------------------- 3
def anim3(cl):
    vp = pd.read_csv(ROOT / "data" / "field" / "vantage_points.csv")
    c = cl.set_index("cluster_id")
    W, H = 900, 690
    mapw = 560
    P = Proj(-118.178, -118.108, 34.118, 34.178, mapw, 24, 76)
    out = [header(W, H, "What a compass would read: City Hall (H1) or the old site (H0)?",
                  "Predicted flight lines from the five parks under H1 and H0.",
                  f'<clipPath id="mapclip3"><rect x="24" y="76" width="{mapw}" height="{f(P.h)}"/></clipPath>')]
    out.append(f'<rect x="24" y="76" width="{mapw}" height="{f(P.h)}" fill="none" stroke="{GRID}"/>')
    out.append(basemap(P, "mapclip3", (-118.178, 34.118, -118.108, 34.178)))
    dur = 8
    out.append(f'<g clip-path="url(#mapclip3)">')
    for r in vp.itertuples():
        x, y = P(r.lon, r.lat)
        h1, h0 = r.bearing_true_to_city_hall, r.bearing_true_to_old_site
        # shortest rotation from h1 to h0
        d = (h0 - h1 + 540) % 360 - 180
        h0u = h1 + d
        d1 = r.dist_to_city_hall_m * P.s / 111320
        d0 = haversine_m(r.lat, r.lon, c.loc["C1", "lat"], c.loc["C1", "lon"]) * P.s / 111320
        ys = f"{-d1:.1f};{-d1:.1f};{-d0:.1f};{-d0:.1f};{-d1:.1f}"
        out.append(f'<g transform="translate({f(x)} {f(y)})"><g transform="rotate({h1:.1f})">'
                   f'<line x1="0" y1="0" x2="0" y2="{-d1:.1f}" stroke="{INK}" stroke-width="1.6" stroke-dasharray="6 4">'
                   f'<animate attributeName="y2" values="{ys}" keyTimes="0;0.35;0.5;0.85;1" dur="{dur}s" '
                   'repeatCount="indefinite"/></line>'
                   f'<animateTransform attributeName="transform" type="rotate" '
                   f'values="{h1:.1f};{h1:.1f};{h0u:.1f};{h0u:.1f};{h1:.1f}" keyTimes="0;0.35;0.5;0.85;1" '
                   f'dur="{dur}s" repeatCount="indefinite"/></g></g>')
    out.append("</g>")
    for cid, lab in [("C1", "La Pintoresca Park"), ("C3", "City Hall")]:
        x, y = P(c.loc[cid, "lon"], c.loc[cid, "lat"])
        col = BLUE if cid == "C1" else ORANGE
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="8" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
                   f'<text x="{f(x + 12)}" y="{f(y + 4)}" font-size="11.5" fill="{INK}" font-weight="bold">{lab}</text>')
    for r in vp.itertuples():
        x, y = P(r.lon, r.lat)
        out.append(f'<path d="M{f(x)} {f(y - 9)} L{f(x + 8)} {f(y + 6)} L{f(x - 8)} {f(y + 6)}Z" fill="{AQUA}" stroke="#fff"/>'
                   f'<text x="{f(x)}" y="{f(y + 21)}" font-size="11" text-anchor="middle" fill="{INK}">{r.vantage_id}</text>')
    # readout table
    tx = 24 + mapw + 30
    for state, (vals, title, col, kt) in enumerate([
            ("bearing_mag_to_city_hall", "H1: flocks fly to City Hall", ORANGE, "0;0.42;0.92;1"),
            ("bearing_mag_to_old_site", "H0: flocks fly to La Pintoresca", BLUE, "0;0.42;0.92;1")]):
        ops = "1;0;1;1" if state == 0 else "0;1;0;0"
        g = [f'<g opacity="{ops[0]}">',
             f'<rect x="{tx}" y="96" width="6" height="26" fill="{col}"/>'
             f'<text x="{tx + 14}" y="114" font-size="14" font-weight="bold" fill="{INK}">{title}</text>',
             f'<text x="{tx}" y="150" font-size="11.5" fill="{INK2}">You would read (magnetic):</text>']
        for j, r in enumerate(vp.itertuples()):
            yy = 182 + 30 * j
            g.append(f'<text x="{tx}" y="{yy}" font-size="13" fill="{INK}">{r.vantage_id} {escape(r.name)}</text>'
                     f'<text x="{W - 40}" y="{yy}" font-size="15" font-weight="bold" fill="{INK}" text-anchor="end">'
                     f'{getattr(r, vals):.0f}°</text>')
        g.append(f'<animate attributeName="opacity" values="{ops}" keyTimes="{kt}" calcMode="discrete" '
                 f'dur="{dur}s" repeatCount="indefinite"/></g>')
        out.append("\n".join(g))
    out.append(f'<text x="{tx}" y="360" font-size="11.5" fill="{INK2}">The gap between the two readings is</text>')
    gaps = []
    for r in vp.itertuples():
        g_ = abs((r.bearing_mag_to_city_hall - r.bearing_mag_to_old_site + 180) % 360 - 180)
        gaps.append(f"{r.vantage_id} {g_:.0f}°")
    out.append(f'<text x="{tx}" y="378" font-size="11.5" fill="{INK2}">{", ".join(gaps)}.</text>')
    out.append(f'<text x="{tx}" y="402" font-size="11.5" fill="{INK2}">Parks with a big gap tell H1 from H0 best.</text>')
    out.append(f'<text x="{tx}" y="436" font-size="11.5" fill="{INK2}">Magnetic = true − 11.3° (WMM2025).</text>')
    out.append(credit(W, H, "Geometry: OpenStreetMap park locations (ODbL); WMM2025 declination; CAL FIRE FRAP perimeter."))
    out.append("</svg>\n")
    (FIG / "anim3_bearings_h1_h0.svg").write_text("\n".join(out))


# --------------------------------------------------------------------------- 4
def anim4(agg):
    W, H = 900, 440
    L, R, T, B = 70, 40, 100, 70
    bins = np.arange(-120, 50, 5)
    pre = np.histogram(agg[agg.period == "pre"].rel_sunset_min, bins)[0]
    post = np.histogram(agg[agg.period == "post"].rel_sunset_min, bins)[0]
    ymax = 70
    X = lambda m: L + (W - L - R) * (m - bins[0]) / (bins[-1] - bins[0])  # noqa: E731
    Y = lambda v: H - B - (H - T - B) * v / ymax  # noqa: E731
    dur = 9
    out = [header(W, H, "The evening, five minutes at a time",
                  f"Start times of all {len(agg)} eBird checklists with 100+ Amazona parrots, relative to local sunset.",
                  f'<clipPath id="sweep"><rect x="{L}" y="{T - 5}" width="{W - L - R}" height="{H - T - B + 10}">'
                  f'<animate attributeName="width" values="0;{W - L - R};{W - L - R}" keyTimes="0;0.8;1" dur="{dur}s" '
                  'repeatCount="indefinite"/></rect></clipPath>')]
    for v in range(0, ymax + 1, 10):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{f(Y(v))}" y2="{f(Y(v))}" stroke="{GRID}"/>'
                   f'<text x="{L - 8}" y="{f(Y(v) + 4)}" font-size="11" fill="{INK2}" text-anchor="end">{v}</text>')
    for m in range(-120, 46, 15):
        lab = "sunset" if m == 0 else (f"{-m} min before" if m < 0 and m % 30 == 0 else (f"+{m}" if m > 0 else ""))
        if lab:
            out.append(f'<text x="{f(X(m))}" y="{H - B + 20}" font-size="11" fill="{INK2}" text-anchor="middle">{lab}</text>')
    g = ['<g clip-path="url(#sweep)">']
    bw = X(5) - X(0)
    for b0, a, b in zip(bins[:-1], pre, post):
        x = X(b0) + 1
        if a:
            g.append(f'<rect x="{f(x)}" y="{f(Y(a))}" width="{f(bw - 2)}" height="{f(Y(0) - Y(a))}" fill="{BLUE}"/>')
        if b:
            g.append(f'<rect x="{f(x)}" y="{f(Y(a + b))}" width="{f(bw - 2)}" height="{f(Y(a) - Y(a + b))}" fill="{ORANGE}"/>')
    g.append("</g>")
    out.append("\n".join(g))
    out.append(f'<line x1="{f(X(0))}" x2="{f(X(0))}" y1="{T}" y2="{H - B}" stroke="{INK}" stroke-width="1.2"/>')
    out.append(f'<line x1="{W - R}" x2="{W - R}" y1="{T - 5}" y2="{H - B}" stroke="{AQUA}" stroke-width="2">'
               f'<animate attributeName="x1" values="{L};{W - R};{W - R}" keyTimes="0;0.8;1" dur="{dur}s" repeatCount="indefinite"/>'
               f'<animate attributeName="x2" values="{L};{W - R};{W - R}" keyTimes="0;0.8;1" dur="{dur}s" repeatCount="indefinite"/>'
               '</line>')
    x45 = X(-45)
    out.append(f'<line x1="{f(x45)}" x2="{f(x45)}" y1="{T}" y2="{H - B}" stroke="{INK2}" stroke-dasharray="4 3"/>'
               f'<text x="{f(x45 - 6)}" y="{T + 12}" font-size="11" fill="{INK}" text-anchor="end">field kit: start here</text>')
    out.append(f'<rect x="{W - R - 230}" y="{T + 2}" width="10" height="10" fill="{BLUE}"/>'
               f'<text x="{W - R - 214}" y="{T + 11}" font-size="11" fill="{INK2}">before the fire ({pre.sum()})</text>'
               f'<rect x="{W - R - 230}" y="{T + 20}" width="10" height="10" fill="{ORANGE}"/>'
               f'<text x="{W - R - 214}" y="{T + 29}" font-size="11" fill="{INK2}">after ({post.sum()})</text>')
    out.append(f'<text x="{L}" y="{T - 12}" font-size="11" fill="{INK2}">checklists per 5 minutes</text>')
    out.append(credit(W, H, "Data: eBird Observation Dataset via GBIF.org (CC BY 4.0). Sunset computed with astral."))
    out.append("</svg>\n")
    (FIG / "anim4_dusk_clock.svg").write_text("\n".join(out))


# --------------------------------------------------------------------------- 5
def anim5(cl):
    inat = load_inat(RAW)
    c = cl.set_index("cluster_id")
    ie = inat[(inat.genus == "Amazona") & inat.rel_sunset_min.between(-90, 30)].copy()
    near = haversine_m(ie.lat.values, ie.lon.values, c.loc["C3", "lat"], c.loc["C3", "lon"]) <= 500
    ie = ie[near]
    months = pd.period_range("2024-01", ie.date.max().to_period("M"), freq="M")
    s = ie.groupby(ie.date.dt.to_period("M")).date.nunique().reindex(months, fill_value=0)
    W, H = 900, 440
    L, R, T, B = 70, 40, 100, 70
    ymax = 31
    bw = (W - L - R) / len(months)
    Y = lambda v: H - B - (H - T - B) * v / ymax  # noqa: E731
    dur = 9
    out = [header(W, H, "Parrots at Pasadena City Hall at dusk, month by month",
                  "Evenings per month with an iNaturalist Amazona record within 500 m of City Hall, "
                  "90 min before to 30 min after sunset.")]
    for v in (0, 10, 20, 30):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{f(Y(v))}" y2="{f(Y(v))}" stroke="{GRID}"/>'
                   f'<text x="{L - 8}" y="{f(Y(v) + 4)}" font-size="11" fill="{INK2}" text-anchor="end">{v}</text>')
    n = len(months)
    for i, (m, v) in enumerate(s.items()):
        x = L + i * bw + 2
        t0 = 0.8 * i / n
        t1 = min(t0 + 0.04, 0.99)
        col = ORANGE if m >= pd.Period("2025-01", "M") else BLUE
        if v:
            out.append(f'<rect x="{f(x)}" width="{f(bw - 4)}" fill="{col}" y="{f(Y(v))}" height="{f(Y(0) - Y(v))}">'
                       f'<animate attributeName="height" values="0;0;{f(Y(0) - Y(v))};{f(Y(0) - Y(v))}" '
                       f'keyTimes="0;{t0:.3f};{t1:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="y" values="{f(Y(0))};{f(Y(0))};{f(Y(v))};{f(Y(v))}" '
                       f'keyTimes="0;{t0:.3f};{t1:.3f};1" dur="{dur}s" repeatCount="indefinite"/></rect>')
        if m.month in (1, 7):
            out.append(f'<text x="{f(x + bw / 2)}" y="{H - B + 18}" font-size="11" fill="{INK2}" text-anchor="middle">'
                       f'{m.strftime("%b")} {m.year}</text>')
    fx = L + months.get_loc(pd.Period("2025-01", "M")) * bw
    out.append(f'<line x1="{f(fx)}" x2="{f(fx)}" y1="{T}" y2="{H - B}" stroke="{INK}"/>'
               f'<text x="{f(fx + 6)}" y="{T + 12}" font-size="11" fill="{INK}">Eaton Fire, Jan 7, 2025</text>')
    out.append(f'<text x="{L}" y="{T - 12}" font-size="11" fill="{INK2}">evenings with a record</text>')
    out.append(credit(W, H, f"Data: iNaturalist research-grade and needs-ID records (per-record licences), through "
                            f"{ie.date.max().date()}. Records carry no counts."))
    out.append("</svg>\n")
    (FIG / "anim5_inat_city_hall.svg").write_text("\n".join(out))


def main():
    agg = pd.read_csv(PRO / "dusk_aggregations.csv", parse_dates=["date"])
    agg["season"] = agg["season"].fillna("")
    cl = pd.read_csv(PRO / "roost_clusters.csv")
    anim1(agg, cl)
    anim2(agg)
    anim3(cl)
    anim4(agg)
    anim5(cl)
    for p in sorted(FIG.glob("anim*.svg")):
        print(f"{p.name}: {p.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
