"""Public-record analysis: where did roost-bound parrot flocks gather at dusk
before and after the Eaton Fire (ignition 2025-01-07 18:18 PST)?

Outputs (data/processed/):
  dusk_aggregations.csv      eBird checklists with >= MIN_COUNT Amazona near dusk
  roost_clusters.csv         DBSCAN clusters of those aggregations
  season_by_cluster.csv      distinct dusk-count nights per cluster x roost season
  inat_evening_by_cluster.csv iNaturalist evening records per cluster x season
  effort_reporting_rates.csv parrot / all-bird record ratio per 1 km cell
  results.json               headline numbers quoted in the README
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import stats
from shapely.geometry import Point, box
from sklearn.cluster import DBSCAN

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from altadena_parrots.records import FIRE_DATE, haversine_m, load_ebird, load_inat  # noqa: E402

RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
MIN_COUNT = 100              # birds on one checklist: a pre-roost aggregation, not a pair
DUSK = (-120, 45)            # checklist start, minutes relative to sunset
EPS_M, MIN_SAMPLES = 350, 4  # DBSCAN on dusk aggregations
RNG = np.random.default_rng(20250107)


def nearest_landmark(lat, lon, lm):
    if lm is None or lm.empty:
        return "", np.nan
    d = haversine_m(lat, lon, lm.geometry.y.values, lm.geometry.x.values)
    k = int(np.argmin(d))
    return lm.name.iloc[k], float(d[k])


def main():
    e = load_ebird(RAW)
    i = load_inat(RAW)
    fire = gpd.read_file(RAW / "eaton_fire_2025_perimeter.geojson").to_crs(32611).geometry.iloc[0]
    places = gpd.read_file(RAW / "tiger2024_places_aoi.geojson")
    lm_path = RAW / "osm_landmarks_aoi.geojson"
    lm = gpd.read_file(lm_path) if lm_path.exists() else None
    if lm is not None:
        lm = lm[lm.kind.isin(["park", "townhall", "school", "college", "university", "library",
                              "hospital", "museum"]) & (lm.name.str.len() > 0)]

    def fire_dist(lat, lon):
        p = gpd.GeoSeries(gpd.points_from_xy(lon, lat), crs=4326).to_crs(32611)
        return np.array([fire.distance(q) if not fire.contains(q) else -fire.boundary.distance(q) for q in p])

    def place_of(lat, lon):
        pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon, lat), crs=4326)
        j = gpd.sjoin(pts, places[["NAME", "geometry"]], how="left", predicate="within")
        return j.groupby(level=0).NAME.first().fillna("unincorporated").values

    # ---------------------------------------------------------------- dusk aggregations
    amz = e[e.genus == "Amazona"]
    agg = amz[(amz["count"] >= MIN_COUNT) & amz.rel_sunset_min.between(*DUSK)].copy()
    # one row per checklist-species already; collapse to one row per checklist (eventID)
    agg = (agg.groupby(agg.eventID.fillna(agg.gbifID.astype(str)))
              .agg(date=("date", "first"), eventTime=("eventTime", "first"), lat=("lat", "first"),
                   lon=("lon", "first"), count=("count", "sum"), rel_sunset_min=("rel_sunset_min", "first"),
                   season=("season", "first"), period=("period", "first"),
                   species=("species", lambda s: ";".join(sorted(set(s))))).reset_index(drop=True))
    X = np.radians(agg[["lat", "lon"]].values)
    lab = DBSCAN(eps=EPS_M / 6_371_008.8, min_samples=MIN_SAMPLES, metric="haversine").fit(X).labels_
    agg["cluster"] = lab

    # ---------------------------------------------------------------- clusters
    rows = []
    for c, g in agg[agg.cluster >= 0].groupby("cluster"):
        w = g["count"].values
        la, lo = np.average(g.lat, weights=w), np.average(g.lon, weights=w)
        name, dname = nearest_landmark(la, lo, lm)
        rows.append({"cluster": c, "lat": round(la, 5), "lon": round(lo, 5), "n_checklists": len(g),
                     "n_nights": g.date.nunique(), "median_count": float(np.median(w)),
                     "max_count": float(w.max()), "first": g.date.min().date().isoformat(),
                     "last": g.date.max().date().isoformat(),
                     "n_pre": int((g.period == "pre").sum()), "n_post": int((g.period == "post").sum()),
                     "nearest_landmark": name, "landmark_dist_m": round(dname, 0) if dname == dname else "",
                     "place": place_of([la], [lo])[0],
                     "dist_to_fire_m": round(float(fire_dist([la], [lo])[0]), 0)})
    cl = pd.DataFrame(rows).sort_values("n_checklists", ascending=False).reset_index(drop=True)
    # stable, human-readable ids: C1 = most-used cluster overall
    idmap = {c: f"C{k+1}" for k, c in enumerate(cl.cluster)}
    cl["cluster_id"] = cl.cluster.map(idmap)
    agg["cluster_id"] = agg.cluster.map(idmap).fillna("unclustered")
    agg["dist_to_fire_m"] = fire_dist(agg.lat.values, agg.lon.values).round(0)
    agg["place"] = place_of(agg.lat.values, agg.lon.values)
    agg.drop(columns="cluster").sort_values("date").to_csv(OUT / "dusk_aggregations.csv", index=False)
    cl.drop(columns="cluster").to_csv(OUT / "roost_clusters.csv", index=False)

    # ---------------------------------------------------------------- season x cluster
    s = agg[agg.season != ""]
    tab = (s.groupby(["season", "cluster_id"]).date.nunique().unstack(fill_value=0))
    tab.to_csv(OUT / "season_by_cluster.csv")

    # ---------------------------------------------------------------- headline: old vs new roost
    main_pre = (cl.sort_values("n_pre", ascending=False).iloc[0])
    main_post = (cl.sort_values("n_post", ascending=False).iloc[0])
    pre_seasons = [f"{y}-{str(y+1)[-2:]}" for y in range(2016, 2024)]
    # eBird via GBIF ends Dec 31, 2025, so 2025-26 holds only Sep-Dec: compare like with like
    sep_dec = s.date.dt.month >= 9
    nights_pre = s[s.season.isin(pre_seasons) & sep_dec].drop_duplicates(["date", "cluster_id"])
    p_old_pre = (nights_pre.cluster_id == main_pre.cluster_id).mean()
    post_nights = s[(s.season == "2025-26") & sep_dec].drop_duplicates(["date", "cluster_id"])
    k_old_post = int((post_nights.cluster_id == main_pre.cluster_id).sum())
    binom = stats.binomtest(k_old_post, len(post_nights), p_old_pre, alternative="less")
    shift_m = float(haversine_m(main_pre.lat, main_pre.lon, main_post.lat, main_post.lon))
    from pyproj import Geod
    az = Geod(ellps="WGS84").inv(main_pre.lon, main_pre.lat, main_post.lon, main_post.lat)[0] % 360

    # last large dusk count at the old cluster, first at the new
    old = agg[agg.cluster_id == main_pre.cluster_id].sort_values("date")
    new = agg[agg.cluster_id == main_post.cluster_id].sort_values("date")
    new_pre_fire = new[new.date < FIRE_DATE]

    # ---------------------------------------------------------------- is the old roost area still birded?
    eff = pd.read_csv(RAW / "effort_aves_1km.csv")
    def cell_of(lat, lon):
        m = eff[(eff.south <= lat) & (lat < eff.north) & (eff.west <= lon) & (lon < eff.east)]
        return m
    old_cell = cell_of(main_pre.lat, main_pre.lon)
    eff_old = {r.period: {"inat_aves": int(r.inat_aves), "ebird_aves": int(r.ebird_gbif_aves),
                          "d1": r.d1, "d2": r.d2} for r in old_cell.itertuples()}
    # expected number of 100+ dusk counts at the old site in 2025 if parrots had kept
    # roosting there and birders had reported them at the pre-fire rate per bird record
    d1p, d2p = pd.Timestamp(eff_old["pre"]["d1"]), pd.Timestamp(eff_old["pre"]["d2"])
    in_cell = lambda df: df[(df.lat >= old_cell.south.iloc[0]) & (df.lat < old_cell.north.iloc[0]) &
                            (df.lon >= old_cell.west.iloc[0]) & (df.lon < old_cell.east.iloc[0])]
    agg_cell = in_cell(agg)
    k_pre = int(agg_cell[(agg_cell.date >= d1p) & (agg_cell.date <= d2p)].shape[0])
    k_post = int(agg_cell[(agg_cell.date >= FIRE_DATE)].shape[0])
    lam = k_pre / eff_old["pre"]["ebird_aves"] * eff_old["post"]["ebird_aves"]
    poisson_p = float(stats.poisson.cdf(k_post, lam))
    # any Amazona record (any count, any hour) within 350 m of the old cluster, after the fire
    near_old = amz[haversine_m(amz.lat, amz.lon, main_pre.lat, main_pre.lon) <= EPS_M]
    near_old_post = near_old[near_old.period == "post"]
    near_old_post_dusk = near_old_post[near_old_post.rel_sunset_min.between(*DUSK)]

    # ---------------------------------------------------------------- effort-normalised reporting rates
    eb_end = e.date.max()
    cells = eff.copy()
    cells["geometry"] = [box(r.west, r.south, r.east, r.north) for r in cells.itertuples()]
    cg = gpd.GeoDataFrame(cells, crs=4326)
    cm = cg.to_crs(32611)
    cg["burned_frac"] = cm.geometry.intersection(fire).area / cm.geometry.area
    def count_in(df, period, d1, d2):
        sub = df[(df.date >= d1) & (df.date <= d2)]
        pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(sub.lon, sub.lat), crs=4326)
        j = gpd.sjoin(pts, cg[cg.period == period][["geometry"]], predicate="within")
        return j.groupby("index_right").size()
    rr = []
    for per in ["pre", "post"]:
        d1, d2 = eff[eff.period == per][["d1", "d2"]].iloc[0]
        d2_eb = min(pd.Timestamp(d2), eb_end)
        ce = count_in(amz, per, pd.Timestamp(d1), d2_eb)
        ci = count_in(i[i.genus == "Amazona"], per, pd.Timestamp(d1), pd.Timestamp(d2))
        sub = cg[cg.period == per].copy()
        sub["ebird_amazona"] = sub.index.map(ce).fillna(0).astype(int)
        sub["inat_amazona"] = sub.index.map(ci).fillna(0).astype(int)
        rr.append(sub)
    rr = pd.concat(rr)
    rr["ebird_rate"] = rr.ebird_amazona / rr.ebird_gbif_aves.replace(0, np.nan)
    rr["inat_rate"] = rr.inat_amazona / rr.inat_aves.replace(0, np.nan)
    rr.drop(columns="geometry").to_csv(OUT / "effort_reporting_rates.csv", index=False)

    def pooled(sub, num, den):
        return sub[num].sum() / sub[den].sum()
    def boot(sub, num, den, n=4000):
        idx = np.arange(len(sub)); vals = []
        a, b = sub[num].values, sub[den].values
        for _ in range(n):
            k = RNG.choice(idx, len(idx)); vals.append(a[k].sum() / max(b[k].sum(), 1))
        return np.percentile(vals, [2.5, 97.5]).tolist()
    rates = {}
    for zone, mask in [("burned (>=50% of cell inside perimeter)", rr.burned_frac >= 0.5),
                       ("unburned (no overlap)", rr.burned_frac == 0)]:
        for per in ["pre", "post"]:
            sub = rr[mask & (rr.period == per)]
            for src, num, den in [("ebird", "ebird_amazona", "ebird_gbif_aves"),
                                  ("inat", "inat_amazona", "inat_aves")]:
                rates.setdefault(zone, {}).setdefault(per, {})[src] = {
                    "rate": pooled(sub, num, den), "ci95": boot(sub, num, den),
                    "parrot_records": int(sub[num].sum()), "all_bird_records": int(sub[den].sum()),
                    "cells": int(len(sub))}

    # ---------------------------------------------------------------- iNaturalist evenings (covers 2026)
    ie = i[(i.genus == "Amazona") & i.rel_sunset_min.between(-90, 30)].copy()
    cent = cl[["cluster_id", "lat", "lon"]]
    D = haversine_m(ie.lat.values[:, None], ie.lon.values[:, None], cent.lat.values[None], cent.lon.values[None])
    ie["cluster_id"] = np.where(D.min(1) <= 500, cent.cluster_id.values[D.argmin(1)], "other")
    ie_tab = ie[ie.season != ""].groupby(["season", "cluster_id"]).date.nunique().unstack(fill_value=0)
    ie_tab.to_csv(OUT / "inat_evening_by_cluster.csv")
    ie_new = ie[ie.cluster_id == main_post.cluster_id]

    res = {
        "data_through": {"ebird_gbif": eb_end.date().isoformat(), "inat": i.date.max().date().isoformat()},
        "n_records": {"ebird_parrot": int(len(e)), "ebird_amazona": int(len(amz)), "inat_parrot": int(len(i))},
        "dusk_rule": {"min_count": MIN_COUNT, "window_min_rel_sunset": DUSK, "n_checklists": int(len(agg)),
                      "dbscan_eps_m": EPS_M, "min_samples": MIN_SAMPLES},
        "old_roost": {**{k: (v.item() if hasattr(v, "item") else v) for k, v in main_pre.items() if k != "cluster"},
                      "last_dusk_aggregation": old.date.max().date().isoformat(),
                      "last_3": old.tail(3)[["date", "count"]].astype(str).values.tolist()},
        "new_roost": {**{k: (v.item() if hasattr(v, "item") else v) for k, v in main_post.items() if k != "cluster"},
                      "first_dusk_aggregation": new.date.min().date().isoformat(),
                      "pre_fire_dusk_aggregations": int(len(new_pre_fire)),
                      "first_post_fire": new[new.date >= FIRE_DATE].date.min().date().isoformat()
                      if (new.date >= FIRE_DATE).any() else None,
                      "inat_evening_records": int(len(ie_new)),
                      "inat_evening_last": ie_new.date.max().date().isoformat() if len(ie_new) else None,
                      "inat_evening_nights_2026": int(ie_new[ie_new.date.dt.year == 2026].date.nunique())},
        "shift": {"distance_m": round(shift_m), "bearing_true_deg": round(az, 1)},
        "old_roost_share_test": {"months": "Sep-Dec only", "pre_seasons": pre_seasons, "unit": "site-evenings with a 100+ dusk count", "pre_share_of_nights": p_old_pre,
                                 "nights_2025_26": int(len(post_nights)), "nights_at_old_2025_26": k_old_post,
                                 "binomial_p_less": binom.pvalue},
        "old_roost_still_birded": {"effort_cell": eff_old,
                                   "amazona_records_within_350m_post_fire": int(len(near_old_post)),
                                   "of_which_dusk": int(len(near_old_post_dusk)),
                                   "dusk_counts_in_cell_pre_2022_2025": k_pre,
                                   "dusk_counts_in_cell_post_2025": k_post,
                                   "expected_post_at_pre_rate": round(lam, 1),
                                   "poisson_p_at_most_observed": poisson_p,
                                   "max_count_post_fire": float(near_old_post["count"].max()) if len(near_old_post) else 0},
        "reporting_rates": rates,
    }
    (OUT / "results.json").write_text(json.dumps(res, indent=2, default=str) + "\n")
    print(cl.drop(columns="cluster").head(12).to_string())
    print(tab.tail(8).to_string())
    print(json.dumps(res, indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()
