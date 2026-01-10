"""Observer-effort layer: total bird (class Aves) records per ~1 km cell and
period, from iNaturalist and from GBIF's eBird Observation Dataset.

Parrot sightings follow birders as much as birds. After the fire, large parts
of Altadena were closed or empty, so a drop in parrot records there could be a
drop in *people*. Dividing parrot records by all-bird records in the same
cell and period gives a reporting rate that is far less biased by effort.
Only counts are requested (per_page=0 / limit=0): no record-level data.
"""
from __future__ import annotations

import csv

import numpy as np

from _common import BBOX, RAW, get_json, record

INAT = "https://api.inaturalist.org/v1/observations"
GBIF = "https://api.gbif.org/v1/occurrence/search"
EBIRD_EOD = "4fa7b334-ce0d-4e88-aaae-2e0c138d049e"
AVES_INAT = 3          # iNaturalist taxon id for class Aves
AVES_GBIF = 212        # GBIF backbone classKey for Aves
DLAT, DLON = 0.01, 0.012   # ~1.11 km x ~1.10 km at 34.2 N
PERIODS = {             # Eaton Fire ignition: 2025-01-07 18:18 PST
    "pre": ("2022-01-08", "2025-01-07"),
    "post": ("2025-01-08", "2026-01-09"),
}


def cells():
    lats = np.round(np.arange(BBOX["south"], BBOX["north"] - 1e-9, DLAT), 4)
    lons = np.round(np.arange(BBOX["west"], BBOX["east"] - 1e-9, DLON), 4)
    for la in lats:
        for lo in lons:
            yield float(la), float(lo), float(round(la + DLAT, 4)), float(round(min(lo + DLON, BBOX["east"]), 4))


def main():
    rows = []
    for (s, w, n, e) in cells():
        for per, (d1, d2) in PERIODS.items():
            inat = get_json(INAT, {"taxon_id": AVES_INAT, "swlat": s, "swlng": w, "nelat": n,
                                   "nelng": e, "d1": d1, "d2": d2, "per_page": 0,
                                   "verifiable": "any"}, pause=0.8)["total_results"]
            eb = get_json(GBIF, {"datasetKey": EBIRD_EOD, "classKey": AVES_GBIF,
                                 "decimalLatitude": f"{s},{n}", "decimalLongitude": f"{w},{e}",
                                 "eventDate": f"{d1},{d2}", "limit": 0}, pause=0.2)["count"]
            rows.append({"south": s, "west": w, "north": n, "east": e, "period": per,
                         "d1": d1, "d2": d2, "inat_aves": inat, "ebird_gbif_aves": eb})
        print(f"  cell {s},{w} done ({len(rows)} rows)", flush=True)
    out = RAW / "effort_aves_1km.csv"
    with open(out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader(); wr.writerows(rows)
    record(out, "iNaturalist API counts + GBIF occurrence-search counts (eBird Observation Dataset)",
           f"{INAT} ; {GBIF}", "Counts only (no records). Underlying data: see per-source licences.",
           notes=f"cell={DLAT}x{DLON} deg, periods={PERIODS}", n_rows=len(rows))


if __name__ == "__main__":
    main()
