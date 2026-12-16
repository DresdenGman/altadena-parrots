"""More README figures, all from the public records already in data/.

    python scripts/make_more_figures.py

Writes figures/fig0_banner, fig6 to fig13 (PNG + SVG). Uses the same palette
and basemap helpers as make_figures.py. fig13 is a method diagram drawn from
predicted bearings at the planned vantage points.
"""
from __future__ import annotations

import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Patch, Wedge

from make_figures import (BLUE, CREDIT, FIG, FIRE_EC, FIRE_FC, GRID, INK, INK2, ORANGE, PRO,
                          RAW, SURF, base, load, scalebar, size)
from altadena_parrots.records import FIRE_DATE, haversine_m, load_ebird, load_inat

AQUA = "#00b894"
MUTED = "#8c8c8c"
SITE_NAMES = {"C1": "La Pintoresca Park", "C3": "Pasadena City Hall"}


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=220)
    plt.close(fig)


def credit(fig, y=0.012, x=0.02, text=CREDIT):
    fig.text(x, y, text, fontsize=6, color=MUTED)


# --------------------------------------------------------------------------- 0 banner
def fig0_banner(fire, places, roads, agg, cl, res):
    fig = plt.figure(figsize=(12, 4.2))
    ax = fig.add_axes([0.0, 0.0, 0.42, 1.0])
    base(ax, fire, places, roads, label_places=False)
    ax.set_xlim(-118.19, -118.08); ax.set_ylim(34.125, 34.205)
    for s in ax.spines.values():
        s.set_visible(False)
    pre = agg[(agg.period == "pre") & (agg.date >= "2016-09-01")]
    post = agg[agg.period == "post"]
    ax.scatter(pre.lon, pre.lat, s=size(pre["count"]) * 0.8, color=BLUE, alpha=0.45, lw=0.5, edgecolor=SURF, zorder=5)
    ax.scatter(post.lon, post.lat, s=size(post["count"]) * 0.8, color=ORANGE, alpha=0.7, lw=0.5, edgecolor=SURF, zorder=6)
    o, n = res["old_roost"], res["new_roost"]
    ax.add_patch(FancyArrowPatch((o["lon"], o["lat"]), (n["lon"], n["lat"]), arrowstyle="-|>", mutation_scale=14,
                                 color=INK, lw=1.6, zorder=8, shrinkA=8, shrinkB=8))
    ax.text(o["lon"] - 0.004, o["lat"] + 0.004, "La Pintoresca Park", fontsize=8, ha="right", color=INK, zorder=9)
    ax.text(n["lon"] + 0.004, n["lat"] - 0.005, "Pasadena City Hall", fontsize=8, ha="left", color=INK, zorder=9)
    ax.text(-118.105, 34.199, "Eaton Fire", fontsize=8, color="#5c5c5c", ha="center", zorder=9)
    tx = fig.add_axes([0.45, 0.0, 0.55, 1.0]); tx.axis("off")
    tx.text(0.0, 0.86, "Where did Pasadena's parrots go\nto roost after the Eaton Fire?", fontsize=19,
            fontweight="bold", color=INK, va="top", linespacing=1.15)
    tx.text(0.0, 0.56, "Public eBird and iNaturalist records, 2013–2026", fontsize=10.5, color=INK2)
    share = res["old_roost_share_test"]
    stats = [(f"{o['n_nights']}", "dusk evenings with 100+\nparrots at La Pintoresca\nbefore the fire", BLUE),
             (f"{share['nights_at_old_2025_26']} of {share['nights_2025_26']}", "such evenings there\nin Sep–Dec 2025", BLUE),
             (f"{n['max_count']:,.0f}", "birds in one dusk count\nat City Hall, 2025", ORANGE),
             (f"{res['shift']['distance_m']/1000:.1f} km", "south-southeast\nshift of the main site", INK)]
    for k, (big, small, col) in enumerate(stats):
        x = k * 0.245
        tx.add_patch(plt.Rectangle((x, 0.13), 0.012, 0.3, color=col, transform=tx.transAxes, lw=0))
        tx.text(x + 0.03, 0.43, big, fontsize=17, fontweight="bold", color=INK, va="top")
        tx.text(x + 0.03, 0.29, small, fontsize=7.8, color=INK2, va="top", linespacing=1.25)
    tx.text(0.0, 0.03, "Data: eBird via GBIF (CC BY 4.0), iNaturalist, CAL FIRE, US Census, OpenStreetMap (ODbL). "
            "Blue = dusk counts before Jan 7, 2025; orange = after.", fontsize=6.4, color=MUTED)
    save(fig, "fig0_banner")


# --------------------------------------------------------------------------- 6 calendar
def fig6_calendar(agg, res):
    years = list(range(2013, 2026))
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True, gridspec_kw=dict(wspace=0.06))
    for ax, cid, col in [(axes[0], "C1", BLUE), (axes[1], "C3", ORANGE)]:
        d = agg[agg.cluster_id == cid]
        nights = d.groupby([d.date.dt.year, d.date.dt.month]).date.nunique()
        M = np.zeros((len(years), 12))
        for (y, m), v in nights.items():
            if y in years:
                M[years.index(y), m - 1] = v
        cmap = LinearSegmentedColormap.from_list(cid, ["#f4f4f4", col])
        vmax = 12
        for i in range(len(years)):
            for j in range(12):
                v = M[i, j]
                ax.add_patch(plt.Rectangle((j + 0.06, i + 0.06), 0.88, 0.88, lw=0,
                                           color=cmap(min(v, vmax) / vmax) if v else "#f4f4f4"))
                if v:
                    ax.text(j + 0.5, i + 0.52, f"{v:.0f}", ha="center", va="center", fontsize=6.4,
                            color=SURF if v >= 5 else INK)
        # fire line: Jan 7, 2025
        fy = years.index(2025)
        ax.plot([0.06 + 6 / 31, 0.06 + 6 / 31], [fy, fy + 1], color=INK, lw=1.4)
        ax.set_xlim(0, 12); ax.set_ylim(len(years), 0)
        ax.set_xticks(np.arange(12) + 0.5, list("JFMAMJJASOND"))
        ax.set_yticks(np.arange(len(years)) + 0.5, years)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{SITE_NAMES[cid]}  ·  {d.date.nunique()} evenings", fontsize=10)
    fig.suptitle("The dusk gathering changed address in 2025", x=0.07, ha="left", fontsize=12.5,
                 fontweight="bold", y=0.985)
    fig.text(0.07, 0.885, "Evenings per month with an eBird count of 100+ Amazona parrots within the site's cluster "
             "(starting 120 min before to 45 min after sunset).\nBlank = none reported. The black bar in 2025 marks the Eaton Fire, Jan 7.", fontsize=8, color=INK2)
    credit(fig, x=0.07, text="Data: eBird Observation Dataset via GBIF.org (CC BY 4.0). eBird data on GBIF end "
           f"{res['data_through']['ebird_gbif']}.")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.80, bottom=0.07)
    save(fig, "fig6_monthly_calendar")


# --------------------------------------------------------------------------- 7 flock sizes
def fig7_flock_sizes(agg, cl):
    top = cl.sort_values("n_nights", ascending=False).head(10)
    order = top.cluster_id.tolist()
    fig, ax = plt.subplots(figsize=(9.6, 5.4))
    rng = np.random.default_rng(7)
    for k, cid in enumerate(order):
        d = agg[agg.cluster_id == cid]
        for per, col, off in [("pre", BLUE, -0.17), ("post", ORANGE, 0.17)]:
            v = d[d.period == per]["count"].values
            if len(v) == 0:
                continue
            y = k + off + rng.uniform(-0.1, 0.1, len(v))
            ax.scatter(v, y, s=11, color=col, alpha=0.55, lw=0, zorder=3)
            med = np.median(v)
            ax.plot([med, med], [k + off - 0.16, k + off + 0.16], color=INK, lw=1.6, zorder=4)
        row = top[top.cluster_id == cid].iloc[0]
        ax.text(1.02, k, f"{row.n_pre} / {row.n_post}", transform=ax.get_yaxis_transform(), fontsize=7.4,
                color=INK2, va="center")
    ax.set_xscale("log")
    ax.set_xticks([100, 200, 500, 1000, 2000], ["100", "200", "500", "1,000", "2,000"])
    ax.set_yticks(range(len(order)), [f"{SITE_NAMES.get(c, top[top.cluster_id == c].nearest_landmark.iloc[0])}"
                                      f" ({top[top.cluster_id == c].place.iloc[0]})" for c in order], fontsize=8)
    ax.set_ylim(len(order) - 0.5, -0.5)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Parrots on one dusk checklist (log scale)")
    ax.text(1.02, 1.02, "counts\nbefore / after", transform=ax.transAxes, fontsize=7.2, color=INK2, va="bottom")
    ax.set_title("Dusk counts at the ten busiest gathering sites", pad=24)
    ax.text(0, 1.02, "Each dot is one eBird checklist with 100+ Amazona near dusk; the black tick is the median.",
            transform=ax.transAxes, fontsize=7.8, color=INK2)
    ax.legend(handles=[Line2D([], [], ls="", marker="o", mfc=BLUE, mec=BLUE, label="before Jan 7, 2025"),
                       Line2D([], [], ls="", marker="o", mfc=ORANGE, mec=ORANGE, label="after"),
                       Line2D([], [], color=INK, lw=1.6, label="median")],
              loc="lower right", fontsize=7.4)
    fig.subplots_adjust(left=0.33, right=0.88, top=0.86, bottom=0.13)
    credit(fig, text="Data: eBird Observation Dataset via GBIF.org (CC BY 4.0).")
    save(fig, "fig7_flock_sizes")


# --------------------------------------------------------------------------- 8 timing
def fig8_timing(agg):
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True, gridspec_kw=dict(hspace=0.35))
    bins = np.arange(-120, 50, 5)
    for ax, per, col, lab in [(axes[0], "pre", BLUE, "Before the fire"), (axes[1], "post", ORANGE, "After the fire")]:
        v = agg[agg.period == per].rel_sunset_min
        ax.hist(v, bins=bins, color=col, rwidth=0.86, zorder=3)
        med = v.median()
        ax.axvline(0, color=INK, lw=1, zorder=4)
        ax.axvline(med, color=INK, lw=1, ls=(0, (3, 2)), zorder=4)
        ax.text(med - 1.5, ax.get_ylim()[1] * 0.92, f"median {abs(med):.0f} min\nbefore sunset", ha="right",
                fontsize=7.4, color=INK, va="top")
        ax.text(1.5, ax.get_ylim()[1] * 0.92, "sunset", fontsize=7.4, color=INK, va="top")
        ax.set_title(f"{lab}  ·  {len(v)} checklists", fontsize=9.5)
        ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_ylabel("checklists")
    axes[1].set_xlabel("Checklist start, minutes relative to local sunset")
    fig.suptitle("When the big dusk counts are made", x=0.08, ha="left", fontsize=12.5, fontweight="bold", y=0.985)
    fig.text(0.08, 0.925, "Start times of eBird checklists with 100+ Amazona parrots, in 5-minute bins. "
             "Field visits in docs/field-kit start 45 min before sunset.", fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.83, bottom=0.12)
    credit(fig, x=0.08, text="Data: eBird Observation Dataset via GBIF.org (CC BY 4.0). Sunset computed with astral.")
    save(fig, "fig8_dusk_timing")


# --------------------------------------------------------------------------- 9 sites dumbbell
def fig9_sites(agg, cl):
    post_start = pd.Timestamp("2025-09-01")
    pre_win = agg[(agg.date >= "2022-09-01") & (agg.date < FIRE_DATE)]
    post_win = agg[agg.date >= post_start]
    pre_n = pre_win.groupby("cluster_id").date.nunique()
    post_n = post_win.groupby("cluster_id").date.nunique()
    ids = sorted(set(pre_n.index) | set(post_n.index), key=lambda c: -(pre_n.get(c, 0) + post_n.get(c, 0)))
    ids = [c for c in ids if c != "unclustered"][:14]
    # per-season rate: pre window = 2022-09-01..2025-01-07 (about 2.35 seasons of Sep-Dec + Jan), post = Sep-Dec 2025
    fig, ax = plt.subplots(figsize=(9.4, 5.8))
    for k, cid in enumerate(ids):
        a, b = pre_n.get(cid, 0), post_n.get(cid, 0)
        ax.plot([a, b], [k, k], color="#cfcfcf", lw=2.2, zorder=2, solid_capstyle="round")
        ax.scatter([a], [k], s=46, color=BLUE, zorder=3, edgecolor=SURF, lw=1.2)
        ax.scatter([b], [k], s=46, color=ORANGE, zorder=4, edgecolor=SURF, lw=1.2)
    names = cl.set_index("cluster_id")
    ax.set_yticks(range(len(ids)), [f"{names.loc[c, 'nearest_landmark']} ({names.loc[c, 'place']})" for c in ids],
                  fontsize=8)
    ax.set_ylim(len(ids) - 0.5, -0.6)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Evenings with a 100+ dusk count")
    ax.set_title("Which gathering sites gained and lost evenings", pad=34)
    ax.text(0, 1.02, "Blue: Sep 2022 – Jan 7, 2025 (about 28 months).  Orange: Sep – Dec 2025 (4 months).\n"
            "The windows differ in length, so compare directions, not gaps.", transform=ax.transAxes, fontsize=7.6, color=INK2)
    fig.subplots_adjust(left=0.36, right=0.97, top=0.86, bottom=0.11)
    credit(fig, text="Data: eBird Observation Dataset via GBIF.org (CC BY 4.0). Sites are DBSCAN clusters (350 m) "
           "named after the nearest OSM landmark.")
    save(fig, "fig9_site_changes")


# --------------------------------------------------------------------------- 10 iNat evenings
def fig10_inat(inat, cl):
    ie = inat[(inat.genus == "Amazona") & inat.rel_sunset_min.between(-90, 30)].copy()
    c = cl.set_index("cluster_id")
    for cid in ("C1", "C3"):
        ie[cid] = haversine_m(ie.lat.values, ie.lon.values, c.loc[cid, "lat"], c.loc[cid, "lon"]) <= 500
    ie = ie[ie.date >= "2019-01-01"]
    months = pd.period_range("2019-01", ie.date.max().to_period("M"), freq="M")
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for cid, col, off in [("C1", BLUE, -0.2), ("C3", ORANGE, 0.2)]:
        s = ie[ie[cid]].groupby(ie[ie[cid]].date.dt.to_period("M")).date.nunique().reindex(months, fill_value=0)
        x = np.arange(len(months)) + off
        ax.bar(x, s.values, width=0.42, color=col, label=f"{SITE_NAMES[cid]} ({s.sum()} evenings)", zorder=3)
    fx = list(months).index(pd.Period("2025-01", "M"))
    ax.axvline(fx - 0.3, color=INK, lw=1)
    ax.text(fx - 0.8, ax.get_ylim()[1] * 0.95, "Eaton Fire\nJan 7, 2025", ha="right", va="top", fontsize=7.4)
    ticks = [k for k, m in enumerate(months) if m.month == 1]
    ax.set_xticks(ticks, [str(months[k].year) for k in ticks])
    ax.set_xlim(-1, len(months))
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_ylabel("evenings with a record")
    ax.legend(loc="upper left", fontsize=7.6)
    ax.set_title("iNaturalist keeps the story going into 2026", pad=22)
    ax.text(0, 1.02, "Evenings per month with an iNaturalist Amazona record within 500 m of each site, "
            "90 min before to 30 min after sunset. iNaturalist records carry no counts.",
            transform=ax.transAxes, fontsize=7.6, color=INK2)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.85, bottom=0.12)
    credit(fig, x=0.07, text="Data: iNaturalist research-grade and needs-ID records (per-record licences), "
           f"through {ie.date.max().date()}.")
    save(fig, "fig10_inat_evenings")


# --------------------------------------------------------------------------- 11 species
def fig11_species(ebird, inat):
    def norm(s):
        return s.replace("Aratinga mitrata", "Psittacara mitratus").replace(
            "Aratinga erythrogenys", "Psittacara erythrogenys").replace("Nandayus nenday", "Aratinga nenday")
    e = ebird[ebird.species.fillna("") != ""].species.map(norm).value_counts()
    i = inat[inat.species.fillna("") != ""].species.map(norm).value_counts()
    sp = (e.add(i, fill_value=0)).sort_values(ascending=False).head(9).index[::-1]
    common = {"Amazona viridigenalis": "Red-crowned Amazon", "Amazona oratrix": "Yellow-headed Amazon",
              "Psittacara mitratus": "Mitred Parakeet", "Brotogeris chiriri": "Yellow-chevroned Parakeet",
              "Amazona finschi": "Lilac-crowned Amazon", "Amazona autumnalis": "Red-lored Amazon",
              "Psittacara erythrogenys": "Red-masked Parakeet", "Aratinga nenday": "Nanday Parakeet",
              "Amazona albifrons": "White-fronted Amazon", "Myiopsitta monachus": "Monk Parakeet",
              "Psittacula krameri": "Rose-ringed Parakeet", "Amazona aestiva": "Turquoise-fronted Amazon"}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, s, col, lab in [(axes[0], e, BLUE, "eBird checklists (via GBIF)"), (axes[1], i, INK2, "iNaturalist records")]:
        v = s.reindex(sp, fill_value=0)
        ax.barh(range(len(sp)), v.values, color=col, height=0.66, zorder=3)
        for k, x in enumerate(v.values):
            ax.text(x, k, f" {x:,.0f}", va="center", fontsize=7.2, color=INK2)
        ax.set_title(lab, fontsize=9.5)
        ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
        for sname in ("top", "right"):
            ax.spines[sname].set_visible(False)
        ax.set_xlim(0, v.max() * 1.2)
    axes[0].set_yticks(range(len(sp)), [f"{common.get(x, x)}\n{x}" for x in sp], fontsize=7.4)
    axes[0].tick_params(axis="y", length=0)
    fig.suptitle("Which parrots are in the records", x=0.25, ha="left", fontsize=12.5, fontweight="bold", y=0.985)
    fig.text(0.25, 0.875, "Records identified to species in the study area, all years. iNaturalist records with obscured locations\n"
             "are left out, which removes all Red-masked Parakeets. Most dusk counts are Red-crowned Amazons (IUCN Endangered).", fontsize=7.8, color=INK2)
    fig.subplots_adjust(left=0.25, right=0.97, top=0.78, bottom=0.1)
    credit(fig, x=0.25, text="Data: eBird via GBIF.org (CC BY 4.0); iNaturalist. Older eBird names mapped to current genera.")
    save(fig, "fig11_species")


# --------------------------------------------------------------------------- 12 records per year
def fig12_effort(ebird, inat):
    fig, ax = plt.subplots(figsize=(9.4, 4.2))
    end_e = ebird.date.max().year
    for df, col, lab, last in [(ebird, BLUE, "eBird parrot records (via GBIF)", end_e),
                               (inat, INK2, "iNaturalist parrot records", inat.date.max().year)]:
        y = df.groupby(df.date.dt.year).size()
        y = y[(y.index >= 2000) & (y.index <= last)]
        ax.plot(y.index, y.values, color=col, lw=2, marker="o", ms=3.5, label=lab, zorder=3)
        ax.text(y.index[-1] + 0.3, y.values[-1], f"{y.values[-1]:,}", fontsize=7.4, color=INK2, va="center")
    ax.axvline(2025.02, color=INK, lw=1)
    ax.text(2024.8, 1.2, "Eaton Fire", ha="right", va="bottom", fontsize=7.4)
    ax.set_yscale("log")
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_ylabel("records per year (log scale)")
    ax.legend(loc="upper left", fontsize=7.6)
    ax.set_title("Reporting keeps growing, so raw counts mislead", pad=32)
    ax.text(0, 1.02, f"Parrot records per year in the study area. eBird data on GBIF end {ebird.date.max().date()}; "
            "iNaturalist runs to the download date (2026 is partial).\nThis is why fig3 compares parrot records "
            "with all bird records instead of raw counts.",
            transform=ax.transAxes, fontsize=7.6, color=INK2)
    fig.subplots_adjust(left=0.08, right=0.95, top=0.82, bottom=0.1)
    credit(fig, x=0.08, text="Data: eBird via GBIF.org (CC BY 4.0); iNaturalist (per-record licences).")
    save(fig, "fig12_records_per_year")


# --------------------------------------------------------------------------- 13 method diagram
def fig13_method(fire, places, roads, res):
    vp = pd.read_csv(RAW.parent / "field" / "vantage_points.csv")
    n = res["new_roost"]
    fig = plt.figure(figsize=(11, 5.4))
    # left: declination
    a = fig.add_axes([0.03, 0.1, 0.3, 0.72]); a.set_aspect("equal"); a.axis("off")
    D = float(vp.declination_2027_deg.iloc[0])
    th = np.linspace(0, 2 * np.pi, 200)
    a.plot(np.cos(th), np.sin(th), color=GRID, lw=1.2)
    for deg in range(0, 360, 30):
        r = np.radians(deg)
        a.plot([0.92 * np.sin(r), np.sin(r)], [0.92 * np.cos(r), np.cos(r)], color="#bdbdbd", lw=0.8)
    a.annotate("", xy=(0, 1.0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6))
    a.text(0, 1.08, "true north", ha="center", fontsize=8)
    r = np.radians(D)
    a.annotate("", xy=(np.sin(r), np.cos(r)), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6))
    a.text(np.sin(r) + 0.05, np.cos(r) + 0.02, "magnetic\nnorth", fontsize=8, color=INK, va="bottom")
    a.add_patch(Wedge((0, 0), 0.45, 90 - D, 90, color=ORANGE, alpha=0.25, lw=0))
    a.text(0.13, 0.5, f"{D:.1f}° E", fontsize=8.5, color=INK, fontweight="bold")
    b = float(vp.loc[vp.vantage_id == "V2", "bearing_mag_to_city_hall"].iloc[0])
    t = b + D
    rr = np.radians(t)
    a.annotate("", xy=(0.95 * np.sin(rr), 0.95 * np.cos(rr)), xytext=(0, 0),
               arrowprops=dict(arrowstyle="-|>", color=AQUA, lw=1.6))
    a.text(0.95 * np.sin(rr) - 0.05, 0.95 * np.cos(rr) - 0.1, f"read {b:.0f}°\n= {t:.0f}° true", fontsize=7.6,
           ha="right", va="top")
    a.set_xlim(-1.25, 1.25); a.set_ylim(-1.2, 1.3)
    a.set_title("1 · Correct the compass", fontsize=10, loc="left")
    a.text(-1.25, -1.22, f"WMM2025 at Pasadena City Hall, 2026–27.\ntrue = magnetic + {D:.1f}°. "
           "Example: Jefferson Park (V2).", fontsize=7.2, color=INK2, va="top")
    # right: wedges from each vantage
    ax = fig.add_axes([0.38, 0.11, 0.6, 0.73])
    base(ax, fire, places, roads, label_places=False)
    ax.set_xlim(-118.18, -118.105); ax.set_ylim(34.115, 34.18)
    from altadena_parrots.triangulate import Bearing, wedge
    bs = [Bearing(r.lat, r.lon, float(r.bearing_true_to_city_hall), 5.0, 1.0, r.vantage_id) for r in vp.itertuples()]
    for bb in bs:
        w = wedge(bb, max_range_m=3200)
        ax.fill(*w.exterior.xy, color=AQUA, alpha=0.13, lw=0, zorder=3)
        ax.plot(*w.exterior.xy, color=AQUA, lw=0.6, alpha=0.7, zorder=3)
        ax.scatter([bb.lon], [bb.lat], marker="^", s=70, color=AQUA, edgecolor=SURF, zorder=6)
        ax.text(bb.lon, bb.lat + 0.0022, bb.label, fontsize=7.6, ha="center", zorder=7)
    ax.scatter([n["lon"]], [n["lat"]], marker="s", s=60, facecolor="none", edgecolor=INK, lw=1.3, zorder=7)
    ax.text(n["lon"] + 0.0025, n["lat"] - 0.003, "City Hall", fontsize=7.6, zorder=7)
    ax.set_title("2 · Cross ±5° wedges from several parks", fontsize=10, loc="left")
    ax.text(0, -0.035, "Wedges: the bearing each park would read if every flock flew to City Hall\n(a prediction, not an "
            "observation). Real readings scatter; their overlap gives a 50 % / 90 % region.",
            transform=ax.transAxes, fontsize=7.2, color=INK2, va="top")
    fig.suptitle("How a compass bearing becomes a roost location", x=0.03, ha="left", fontsize=12.5,
                 fontweight="bold", y=0.985)
    fig.text(0.03, 0.925, "The field method in two steps.",
             fontsize=8, color=INK2)
    save(fig, "fig13_method_diagram")


def main():
    fire, places, roads, agg, cl, res = load()
    fig0_banner(fire, places, roads, agg, cl, res)
    fig6_calendar(agg, res)
    fig7_flock_sizes(agg, cl)
    fig8_timing(agg)
    fig9_sites(agg, cl)
    ebird = load_ebird(RAW)
    inat = load_inat(RAW)
    fig10_inat(inat, cl)
    fig11_species(ebird, inat)
    fig12_effort(ebird, inat)
    fig13_method(fire, places, roads, res)
    print("wrote fig0, fig6-fig13")


if __name__ == "__main__":
    main()
