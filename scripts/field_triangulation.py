"""Field kit figures.

    python scripts/field_triangulation.py

1. Always draws figures/fig4_field_plan.png: the five planned public vantage
   points around Pasadena City Hall and, as dashed lines, the bearings you
   would read IF flocks head for City Hall (hypothesis H1) or for the old
   La Pintoresca Park site (H0). These lines are predictions, not sightings.
2. Draws figures/fig5_field_triangulation.png and writes
   data/processed/field_fixes.csv only when data/field/observations.csv holds
   bearings from at least two vantage points on the same evening. Otherwise it
   prints what is missing and stops. It never fills in or simulates rows.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from make_figures import BLUE, CREDIT, FIG, GRID, INK, INK2, ORANGE, PRO, RAW, SURF, base  # noqa: E402

from altadena_parrots.field import load_observations, usable_evenings  # noqa: E402
from altadena_parrots.triangulate import (GEOD, hpd_polygon, least_squares_fix,  # noqa: E402
                                          likelihood_surface, wedge)

FIELD = ROOT / "data" / "field"
AQUA = "#00b894"     # categorical slot 3 (validated with slots 1-2): vantage points / field bearings
PARK = "#ececec"
ZOOM = 0.042         # half-width of the field map in degrees of longitude


def zoom(ax, lat, lon):
    k = np.cos(np.radians(lat))
    ax.set_xlim(lon - ZOOM, lon + ZOOM)
    ax.set_ylim(lat - ZOOM * k * 0.82, lat + ZOOM * k * 0.82)


def ray(lat, lon, az, dist):
    lo, la, _ = GEOD.fwd(lon, lat, az, dist)
    return lo, la


def plan_figure(fire, places, roads, green, res, vp):
    new, old = res["new_roost"], res["old_roost"]
    fig, ax = plt.subplots(figsize=(8.4, 7.4))
    base(ax, fire, places, roads, label_places=False)
    green.plot(ax=ax, facecolor=PARK, edgecolor="none", zorder=1)
    zoom(ax, new["lat"], new["lon"])
    ax.set_xlabel(""); ax.set_ylabel("")
    for r in vp.itertuples():
        _, _, d_old = GEOD.inv(r.lon, r.lat, old["lon"], old["lat"])
        for (tlat, tlon), col, az, d in [((new["lat"], new["lon"]), ORANGE, r.bearing_true_to_city_hall,
                                          r.dist_to_city_hall_m),
                                         ((old["lat"], old["lon"]), BLUE, r.bearing_true_to_old_site, d_old)]:
            lo, la = ray(r.lat, r.lon, az, d - 120)
            ax.plot([r.lon, lo], [r.lat, la], color=col, lw=1.3, ls=(0, (4, 3)), zorder=4, alpha=0.9)
        ax.scatter([r.lon], [r.lat], marker="^", s=120, color=AQUA, edgecolor=SURF, lw=1.5, zorder=7)
        dx = 0.0025 if r.lon <= new["lon"] - 0.01 else 0.0025
        ha = "left"
        if r.vantage_id in ("V5", "V4"):
            dx, ha = -0.0025, "right"
        ax.text(r.lon + dx, r.lat + 0.0018,
                f"{r.vantage_id} {r.name}\nH1 read {r.bearing_mag_to_city_hall:.0f}° magnetic",
                fontsize=7.4, color=INK, ha=ha, va="bottom", zorder=8,
                bbox=dict(boxstyle="round,pad=0.2", fc=SURF, ec="none", alpha=0.8))
    ax.scatter([new["lon"]], [new["lat"]], marker="s", s=90, facecolor="none", edgecolor=INK, lw=1.4, zorder=8)
    ax.scatter([old["lon"]], [old["lat"]], marker="o", s=100, facecolor="none", edgecolor=INK, lw=1.4, zorder=8)
    ax.text(new["lon"] + 0.0022, new["lat"] - 0.0035, "Pasadena City Hall\n(largest dusk counts 2025-26)",
            fontsize=7.4, color=INK, va="top", zorder=8)
    ax.text(old["lon"] - 0.0025, old["lat"] + 0.0012, "La Pintoresca Park\n(main site until Jan 2025)",
            fontsize=7.4, color=INK, va="bottom", ha="right", zorder=8)
    # scale bar, 1 km
    x0, y0 = ax.get_xlim()[0] + 0.004, ax.get_ylim()[0] + 0.004
    dlon = 1 / (111.320 * np.cos(np.radians(new["lat"])))
    ax.plot([x0, x0 + dlon], [y0, y0], color=INK2, lw=1.5, solid_capstyle="butt", zorder=9)
    ax.text(x0 + dlon / 2, y0 + 0.0012, "1 km", ha="center", fontsize=7, color=INK2, zorder=9)
    D = vp.declination_2027_deg.mean()
    ax.set_title("Field plan: five public vantage points around the current dusk gathering", pad=22)
    ax.text(0, 1.012, f"Dashed lines are predictions, not sightings. Magnetic bearings use WMM2025 declination "
            f"{D:.1f}° E for Dec 2026 – Jan 2027.", transform=ax.transAxes, fontsize=7.6, color=INK2)
    handles = [Line2D([], [], ls="", marker="^", ms=9, mfc=AQUA, mec=SURF, label="vantage point (public park)"),
               Line2D([], [], color=ORANGE, ls=(0, (4, 3)), lw=1.3, label="H1: flocks head for City Hall"),
               Line2D([], [], color=BLUE, ls=(0, (4, 3)), lw=1.3, label="H0: flocks head for the old site"),
               Patch(facecolor=PARK, label="parks and open space (OSM)")]
    ax.legend(handles=handles, loc="lower right", fontsize=7.4, framealpha=0.9, frameon=True,
              edgecolor="none", facecolor=SURF)
    fig.text(0.01, 0.008, CREDIT.replace("eBird Observation Dataset via GBIF.org (CC BY 4.0); iNaturalist "
                                         "(per-record licences); ", ""), fontsize=6, color="#8c8c8c")
    fig.tight_layout(rect=(0, 0.02, 1, 0.975))
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"fig4_field_plan.{ext}", dpi=220)
    plt.close(fig)


def fix_figure(fire, places, roads, res, day, bs, fix, h50, h90, pooled=False):
    fig, ax = plt.subplots(figsize=(8.4, 7.4))
    base(ax, fire, places, roads, label_places=False)
    zoom(ax, fix["lat"], fix["lon"])
    ax.set_xlabel(""); ax.set_ylabel("")
    for b in bs:
        w = wedge(b, max_range_m=6000)
        ax.fill(*w.exterior.xy, color=AQUA, alpha=0.10, lw=0, zorder=3)
        ax.plot(*w.exterior.xy, color=AQUA, lw=0.6, alpha=0.6, zorder=3)
        lo, la = ray(b.lat, b.lon, b.bearing_true, 6000)
        ax.plot([b.lon, lo], [b.lat, la], color=AQUA, lw=1.2, zorder=4)
        ax.scatter([b.lon], [b.lat], marker="^", s=80, color=AQUA, edgecolor=SURF, zorder=6)
    for poly, a in ((h90, 0.25), (h50, 0.5)):
        geoms = getattr(poly, "geoms", [poly])
        for g in geoms:
            ax.fill(*g.exterior.xy, color=INK, alpha=a, lw=0, zorder=5)
    ax.scatter([fix["lon"]], [fix["lat"]], marker="+", s=120, color=INK, lw=1.6, zorder=7)
    when = f"evenings {day} (pooled)" if pooled else f"evening of {day}"
    ax.set_title(f"Roost fix from {len(bs)} compass bearings, {when}", pad=22)
    note = ("Wedges: ± each bearing's recorded error. Dark: 50% and 90% highest-density regions "
            "(von Mises errors, 10% outlier floor).")
    if pooled:
        note += " Pooled: assumes one roost on all evenings."
    ax.text(0, 1.012, note, transform=ax.transAxes, fontsize=7.6, color=INK2)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"fig5_field_triangulation.{ext}", dpi=220)
    plt.close(fig)


def main():
    pooled = "--pool" in sys.argv[1:]
    fire = gpd.read_file(RAW / "eaton_fire_2025_perimeter.geojson")
    places = gpd.read_file(RAW / "tiger2024_places_aoi.geojson")
    roads = gpd.read_file(RAW / "osm_roads_aoi.geojson")
    green = gpd.read_file(RAW / "osm_green_aoi.geojson")
    res = json.loads((PRO / "results.json").read_text())
    vp = pd.read_csv(FIELD / "vantage_points.csv")
    plan_figure(fire, places, roads, green, res, vp)
    print("wrote figures/fig4_field_plan.png")

    obs = load_observations(FIELD / "observations.csv")
    evenings = usable_evenings(obs, pool=pooled)
    if not evenings:
        need = "across the pooled evenings" if pooled else "on the same evening (or run with --pool)"
        print(f"observations.csv has {len(obs)} usable rows; a fix needs bearings from at least two vantage "
              f"points {need}. No triangulation figure drawn.")
        return
    rows = []
    last = None
    for day, bs in sorted(evenings.items()):
        c = (np.mean([b.lat for b in bs]), np.mean([b.lon for b in bs]))
        try:
            fix = least_squares_fix(bs, center=c)
        except ValueError as e:
            print(f"{day}: {e}")
            continue
        X, Y, P = likelihood_surface(bs, bounds_m=(-6000, -6000, 6000, 6000), res_m=25, center=c)
        h50, _ = hpd_polygon(X, Y, P, 0.5, 25, center=c)
        h90, _ = hpd_polygon(X, Y, P, 0.9, 25, center=c)
        a90 = gpd.GeoSeries([h90], crs=4326).to_crs(32611).area.iloc[0] / 1e4
        rows.append(dict(date_local=day, pooled=pooled, n_bearings=len(bs), n_vantages=len({b.label.split()[0] for b in bs}),
                         fix_lat=round(fix["lat"], 5), fix_lon=round(fix["lon"], 5),
                         rms_perp_m=round(fix["rms_perp_m"], 1), all_in_front=fix["all_in_front"],
                         hpd90_area_ha=round(a90, 1)))
        last = (day, bs, fix, h50, h90)
    if rows:
        pd.DataFrame(rows).to_csv(PRO / "field_fixes.csv", index=False)
        fix_figure(fire, places, roads, res, *last, pooled=pooled)
        print(f"wrote data/processed/field_fixes.csv ({len(rows)} evenings) and figures/fig5_field_triangulation.png")


if __name__ == "__main__":
    main()
