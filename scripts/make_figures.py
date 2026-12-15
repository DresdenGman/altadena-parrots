"""Research figures for the README (static PNG + SVG, light surface).

Palette: the validated default categorical slots 1-2 (blue #257de0 = before
the fire, orange #f47230 = after), a blue<->red diverging pair with a gray
midpoint for change maps, and neutral grays for context. The fire perimeter is
gray with a 45-degree hatch, never a data colour.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RAW, PRO, FIG = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "figures"
FIG.mkdir(exist_ok=True)

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
FIRE_FC, FIRE_EC = "#d9d9d9", "#8c8c8c"
DIV = LinearSegmentedColormap.from_list(
    "blue_gray_red", ["#0f4a96", "#519ced", "#efefef", "#f08a8b", "#a3262a"])
mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlecolor": INK,
    "axes.titlelocation": "left", "figure.facecolor": SURF, "axes.facecolor": SURF,
    "savefig.facecolor": SURF, "hatch.color": FIRE_EC, "hatch.linewidth": 0.6,
    "legend.frameon": False,
})
XLIM, YLIM = (-118.195, -118.035), (34.085, 34.215)
CREDIT = ("Data: eBird Observation Dataset via GBIF.org (CC BY 4.0); iNaturalist (per-record licences); "
          "CAL FIRE FRAP perimeters (CC BY); US Census TIGER/Line 2024; (c) OpenStreetMap contributors (ODbL).")


def base(ax, fire, places, roads, label_places=True):
    """Shared quiet basemap: places, major roads, fire perimeter (hatched)."""
    roads[roads.highway.isin(["motorway", "trunk"])].plot(ax=ax, color="#c9c9c9", lw=1.0, zorder=1)
    roads[roads.highway.isin(["primary", "secondary"])].plot(ax=ax, color="#dedede", lw=0.6, zorder=1)
    places.boundary.plot(ax=ax, color="#b3b3b3", lw=0.6, ls="-", zorder=2)
    fire.plot(ax=ax, facecolor=FIRE_FC, edgecolor=FIRE_EC, hatch="////", lw=0.8, alpha=0.55, zorder=2)
    if label_places:
        for name, (x, y) in {"ALTADENA": (-118.128, 34.196), "PASADENA": (-118.172, 34.158),
                             "SOUTH\nPASADENA": (-118.160, 34.108), "SAN MARINO": (-118.110, 34.118),
                             "TEMPLE CITY": (-118.060, 34.090), "SIERRA MADRE": (-118.052, 34.168),
                             "EAST\nPASADENA": (-118.080, 34.142)}.items():
            ax.text(x, y, name, color="#9a9a9a", fontsize=6.5, ha="center", va="center",
                    fontweight="bold", zorder=3, linespacing=0.9)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_aspect(1 / np.cos(np.radians(34.15)))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel(""); ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_color(GRID)


def scalebar(ax, km=2, x0=-118.19, y0=34.089):
    dlon = km / (111.320 * np.cos(np.radians(34.15)))
    ax.plot([x0, x0 + dlon], [y0, y0], color=INK2, lw=1.5, solid_capstyle="butt", zorder=6)
    ax.text(x0 + dlon / 2, y0 + 0.0018, f"{km} km", ha="center", fontsize=7, color=INK2, zorder=6)
    ax.annotate("N", xy=(x0 + 0.003, y0 + 0.016), xytext=(x0 + 0.003, y0 + 0.008),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1), ha="center", fontsize=7, color=INK2)


def size(c):
    return 6 + 70 * np.sqrt(np.asarray(c, float) / 1000.0)


def load():
    fire = gpd.read_file(RAW / "eaton_fire_2025_perimeter.geojson")
    places = gpd.read_file(RAW / "tiger2024_places_aoi.geojson")
    roads = gpd.read_file(RAW / "osm_roads_aoi.geojson")
    agg = pd.read_csv(PRO / "dusk_aggregations.csv", parse_dates=["date"])
    cl = pd.read_csv(PRO / "roost_clusters.csv")
    res = json.loads((PRO / "results.json").read_text())
    return fire, places, roads, agg, cl, res


def fig1_map(fire, places, roads, agg, cl, res):
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.6), gridspec_kw=dict(wspace=0.03))
    pre = agg[(agg.season.isin([f"{y}-{str(y+1)[-2:]}" for y in range(2016, 2025)])) & (agg.period == "pre")]
    post = agg[agg.season == "2025-26"]
    old, new = res["old_roost"], res["new_roost"]
    for ax, d, col, title in [
        (axes[0], pre, BLUE, "Before: Sep 2016 – Jan 7, 2025"),
        (axes[1], post, ORANGE, "After: roost season Sep 2025 – Mar 2026")]:
        base(ax, fire, places, roads)
        ax.scatter(d.lon, d.lat, s=size(d["count"]), color=col, alpha=0.55, lw=0.6,
                   edgecolor=SURF, zorder=5)
        ax.set_title(title, fontsize=9.5, pad=6)
        ax.text(0.01, 0.985, f"{len(d)} eBird checklists, {d.date.nunique()} evenings",
                transform=ax.transAxes, va="top", fontsize=7.5, color=INK2)
    for ax in axes:
        ax.scatter([old["lon"]], [old["lat"]], marker="o", s=90, facecolor="none",
                   edgecolor=INK, lw=1.2, zorder=7)
        ax.scatter([new["lon"]], [new["lat"]], marker="s", s=80, facecolor="none",
                   edgecolor=INK, lw=1.2, zorder=7)
    axes[0].annotate("Fair Oaks Ave corridor\n(Washington Blvd to Orange Grove)\n"
                     f"{old['n_nights']} evenings, up to {old['max_count']:,.0f} birds",
                     xy=(old["lon"], old["lat"]), xytext=(-118.192, 34.198), fontsize=7.2, color=INK,
                     arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=8)
    n_new = post[post.cluster_id == new["cluster_id"]].date.nunique()
    axes[1].annotate(f"Pasadena City Hall\n{n_new} evenings with a\n100+ count in 2025-26,\n"
                     f"up to {new['max_count']:,.0f} birds",
                     xy=(new["lon"], new["lat"]), xytext=(-118.192, 34.121), fontsize=7.2, color=INK,
                     arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=8)
    arr = FancyArrowPatch((old["lon"], old["lat"]), (new["lon"], new["lat"]), arrowstyle="-|>",
                          mutation_scale=11, color=INK, lw=1.2, zorder=8, shrinkA=6, shrinkB=6)
    axes[1].add_patch(arr)
    axes[1].text((old["lon"] + new["lon"]) / 2 + 0.003, (old["lat"] + new["lat"]) / 2,
                 f"{res['shift']['distance_m']/1000:.1f} km\n{res['shift']['bearing_true_deg']:.0f}° true",
                 fontsize=7.2, color=INK, va="center", zorder=8)
    axes[1].text(-118.096, 34.205, "Eaton Fire\nperimeter", fontsize=7.5, color="#5c5c5c", ha="center", zorder=8)
    scalebar(axes[0])
    handles = [Line2D([], [], ls="", marker="o", ms=np.sqrt(size(c)), mfc="#9a9a9a", mec=SURF, alpha=0.8,
                      label=f"{c:,} birds") for c in (100, 500, 2000)]
    handles += [Line2D([], [], ls="", marker="o", ms=7, mfc=BLUE, mec=SURF, label="before fire"),
                Line2D([], [], ls="", marker="o", ms=7, mfc=ORANGE, mec=SURF, label="after fire"),
                Patch(facecolor=FIRE_FC, edgecolor=FIRE_EC, hatch="////", label="Eaton Fire 2025 (CAL FIRE)"),
                Line2D([], [], ls="", marker="o", ms=8, mfc="none", mec=INK, label="main site before"),
                Line2D([], [], ls="", marker="s", ms=8, mfc="none", mec=INK, label="main site after")]
    fig.legend(handles=handles, loc="lower center", ncol=8, fontsize=7.2, bbox_to_anchor=(0.55, 0.03),
               handletextpad=0.3, columnspacing=1.1)
    fig.suptitle("Where Pasadena's parrots gathered at dusk, before and after the Eaton Fire",
                 x=0.125, ha="left", fontsize=12.5, fontweight="bold", color=INK, y=0.985)
    fig.text(0.125, 0.935, f"eBird checklists with ≥{res['dusk_rule']['min_count']} Amazona parrots "
             "starting between 120 min before and 45 min after local sunset. Circle area ∝ birds counted.",
             fontsize=8, color=INK2)
    fig.text(0.125, 0.012, CREDIT, fontsize=6, color="#8c8c8c")
    fig.subplots_adjust(left=0.125, right=0.985, top=0.885, bottom=0.10)
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"fig1_roost_shift_map.{ext}", dpi=220)
    plt.close(fig)


def fig2_timeline(agg, cl, res):
    order = ["C1", "C9", "C17", "C16", "C8", "C11", "C3", "C15", "C5", "C12", "C18", "C2", "C4", "C14"]
    cl = cl.set_index("cluster_id")
    def label(c):
        r = cl.loc[c]
        nm, dd = r.get("nearest_landmark", ""), r.get("landmark_dist_m", np.nan)
        if not isinstance(nm, str) or not nm:
            return f"{c} · {r.place}"
        nm = nm.replace(" Elementary School", " Elem.").replace(" High School", " HS")
        return f"{c} · {nm}" if dd <= 250 else f"{c} · {r.place}, near {nm}"
    order = [c for c in order if c in cl.index]
    d = agg[agg.cluster_id.isin(order) & (agg.date >= "2013-07-01")].copy()
    ypos = {c: k for k, c in enumerate(order[::-1])}
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(11.2, 6.6), sharex=True,
                                  gridspec_kw=dict(height_ratios=[5.2, 1.0], hspace=0.12))
    for per, col in (("pre", BLUE), ("post", ORANGE)):
        s = d[d.period == per]
        ax.scatter(s.date, s.cluster_id.map(ypos), s=size(s["count"]) * 0.6, color=col, alpha=0.6,
                   lw=0.5, edgecolor=SURF, zorder=3)
    ax.axvline(pd.Timestamp("2025-01-07"), color=INK2, lw=1.5, ls=(0, (6, 4)), zorder=2)
    ax.text(pd.Timestamp("2025-01-07"), len(order) - 0.35, "  Eaton Fire\n  Jan 7, 2025", fontsize=7.5,
            color=INK, va="top")
    for y in range(2013, 2026):
        ax.axvspan(pd.Timestamp(f"{y}-09-01"), pd.Timestamp(f"{y+1}-03-31"), color="#f4f4f4", zorder=0, lw=0)
    ax.set_yticks(list(ypos.values()), [label(c) for c in ypos])
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(axis="y", length=0, labelsize=7.5)
    ax.tick_params(axis="x", labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_title("Evenings with a 100+ parrot count, by gathering site", pad=24)
    ax.text(0, 1.02, "One dot per eBird checklist starting 120 min before to 45 min after sunset. "
            "Gray bands: Sep–Mar roost season. Dot area ∝ birds counted.", transform=ax.transAxes,
            fontsize=7.8, color=INK2)
    handles = [Line2D([], [], ls="", marker="o", ms=7, mfc=BLUE, mec=SURF, label="before the fire"),
               Line2D([], [], ls="", marker="o", ms=7, mfc=ORANGE, mec=SURF, label="after the fire")]
    ax.legend(handles=handles, loc="lower left", fontsize=7.5, ncol=2, bbox_to_anchor=(0.0, -0.02))
    eb_end = pd.Timestamp(res["data_through"]["ebird_gbif"])
    ax.axvspan(eb_end, pd.Timestamp("2026-12-31"), color="#fafafa", zorder=1, lw=0, hatch="\\\\\\\\", ec="#e2e2e2")
    ax.text(eb_end + pd.Timedelta(days=170), len(order) / 2, "eBird data via GBIF\nend Dec 31, 2025",
            fontsize=7, color=INK2, ha="center", va="center", rotation=90)
    # iNaturalist evening records at the new site: shows the roost persisting into 2026
    from altadena_parrots.records import haversine_m, load_inat
    i = load_inat(RAW)
    new = res["new_roost"]
    ie = i[(i.genus == "Amazona") & i.rel_sunset_min.between(-90, 30) &
           (haversine_m(i.lat, i.lon, new["lat"], new["lon"]) <= 500)]
    m = ie.groupby(ie.date.dt.to_period("M")).date.nunique()
    m.index = m.index.to_timestamp() + pd.Timedelta(days=14)
    ax2.bar(m.index, m.values, width=22, color=ORANGE, edgecolor=SURF, lw=0.5)
    ax2.set_ylabel("nights /\nmonth", fontsize=7.5, rotation=0, ha="right", va="center")
    ax2.set_ylim(0, 31)
    ax2.set_yticks([0, 15, 30])
    for s in ("top", "right", "left"):
        ax2.spines[s].set_visible(False)
    ax2.grid(axis="y", color=GRID, lw=0.8); ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=7.5, length=0)
    ax2.text(0.0, 1.05, "iNaturalist: evenings with a photo-documented Amazona within 500 m of Pasadena City Hall "
             "(90 min before to 30 min after sunset).\nMostly one organised photo survey, so bar heights track survey "
             "effort, not the number of birds.", transform=ax2.transAxes, fontsize=7.2, color=INK2)
    ax2.set_xlim(pd.Timestamp("2013-07-01"), pd.Timestamp("2026-12-31"))
    fig.text(0.01, 0.008, CREDIT, fontsize=6, color="#8c8c8c")
    fig.subplots_adjust(left=0.27, right=0.985, top=0.9, bottom=0.07)
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"fig2_roost_timeline.{ext}", dpi=220)
    plt.close(fig)


def fig3_effort(fire, places, roads, res):
    rr = pd.read_csv(PRO / "effort_reporting_rates.csv")
    w = rr.pivot_table(index=["south", "west", "north", "east"], columns="period",
                       values=["ebird_amazona", "ebird_gbif_aves", "burned_frac"]).reset_index()
    w.columns = ["_".join([c for c in col if c]) for col in w.columns]
    MIN_EFF = 50
    ok = (w.ebird_gbif_aves_pre >= MIN_EFF) & (w.ebird_gbif_aves_post >= MIN_EFF)
    # +0.5 continuity correction so cells with zero parrots stay finite
    rpre = (w.ebird_amazona_pre + 0.5) / w.ebird_gbif_aves_pre
    rpost = (w.ebird_amazona_post + 0.5) / w.ebird_gbif_aves_post
    w["log2_ratio"] = np.where(ok, np.log2(rpost / rpre), np.nan)
    from shapely.geometry import box
    g = gpd.GeoDataFrame(w, geometry=[box(r.west, r.south, r.east, r.north) for r in w.itertuples()], crs=4326)
    fig = plt.figure(figsize=(11.2, 5.6))
    ax = fig.add_axes([0.03, 0.10, 0.58, 0.80])
    base(ax, fire.iloc[0:0], places, roads, label_places=False)
    norm = TwoSlopeNorm(vmin=-3, vcenter=0, vmax=3)
    g[g.log2_ratio.notna()].plot(ax=ax, column="log2_ratio", cmap=DIV, norm=norm, edgecolor=SURF, lw=0.8,
                                 zorder=3, alpha=0.95)
    g[g.log2_ratio.isna()].plot(ax=ax, facecolor="none", edgecolor="#e3e3e3", lw=0.5, zorder=3)
    fire.boundary.plot(ax=ax, color=INK, lw=1.1, zorder=5)
    ax.text(-118.096, 34.205, "Eaton Fire perimeter", fontsize=7.5, color=INK, ha="center", zorder=8)
    old, new = res["old_roost"], res["new_roost"]
    ax.scatter([old["lon"]], [old["lat"]], marker="o", s=70, facecolor="none", edgecolor=INK, lw=1.2, zorder=7)
    ax.scatter([new["lon"]], [new["lat"]], marker="s", s=60, facecolor="none", edgecolor=INK, lw=1.2, zorder=7)
    scalebar(ax)
    ax.set_xlabel(""); ax.set_ylabel("")
    ax.text(0.99, 0.01, "○ main dusk site before    □ main dusk site after", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7.2, color=INK, zorder=9,
            bbox=dict(boxstyle="round,pad=0.3", fc=SURF, ec="none", alpha=0.85))
    ax.set_title("Change in how often birders report parrots, per 1 km cell", fontsize=10.5, pad=20)
    ax.text(0, 1.015, "log2[(parrot records / all bird records) after ÷ before], eBird. Blank cells: < "
            f"{MIN_EFF} bird records in either period.", transform=ax.transAxes, fontsize=7.5, color=INK2)
    cax = fig.add_axes([0.08, 0.075, 0.45, 0.022])
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=DIV), cax=cax, orientation="horizontal")
    cb.set_ticks([-3, -2, -1, 0, 1, 2, 3], labels=["⅛×", "¼×", "½×", "same", "2×", "4×", "8×"])
    cb.outline.set_visible(False); cax.tick_params(labelsize=7.5, length=0)
    # right: pooled rates with bootstrap CIs
    bx = fig.add_axes([0.70, 0.22, 0.28, 0.62])
    rates = res["reporting_rates"]
    zones = list(rates.keys())
    ylab = ["Burned cells\n(≥50% inside perimeter)", "Unburned cells"]
    for k, z in enumerate(zones):
        for j, (per, col) in enumerate((("pre", BLUE), ("post", ORANGE))):
            r = rates[z][per]["ebird"]
            y = k + (0.16 if per == "pre" else -0.16)
            lo, hi = r["ci95"]
            bx.plot([lo * 100, hi * 100], [y, y], color=col, lw=2, solid_capstyle="round")
            bx.scatter([r["rate"] * 100], [y], s=48, color=col, edgecolor=SURF, lw=1.5, zorder=3)
            bx.text(hi * 100 + 0.08, y, f"{r['rate']*100:.1f}%", va="center", fontsize=7.5, color=INK)
    bx.set_yticks(range(len(zones)), ylab)
    bx.set_ylim(-0.6, len(zones) - 0.4); bx.invert_yaxis()
    bx.set_xlim(0, max(rates[z][p]["ebird"]["ci95"][1] for z in zones for p in ("pre", "post")) * 100 + 0.8)
    bx.set_xlabel("Parrot (Amazona) share of all eBird bird records, %", fontsize=7.8)
    bx.grid(axis="x", color=GRID, lw=0.8); bx.set_axisbelow(True)
    for s in ("top", "right", "left"):
        bx.spines[s].set_visible(False)
    bx.tick_params(axis="y", length=0, labelsize=7.8)
    bx.set_title("Pooled rate, 95% bootstrap CI over cells", fontsize=9, pad=8)
    handles = [Line2D([], [], color=BLUE, marker="o", lw=2, label="Jan 2022 – Jan 7, 2025"),
               Line2D([], [], color=ORANGE, marker="o", lw=2, label="Jan 8 – Dec 31, 2025")]
    bx.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.17), fontsize=7.5, ncol=1)
    fig.text(0.03, 0.012, CREDIT, fontsize=6, color="#8c8c8c")
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"fig3_effort_corrected_change.{ext}", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    fire, places, roads, agg, cl, res = load()
    fig1_map(fire, places, roads, agg, cl, res)
    fig2_timeline(agg, cl, res)
    fig3_effort(fire, places, roads, res)
    print("figures written")
