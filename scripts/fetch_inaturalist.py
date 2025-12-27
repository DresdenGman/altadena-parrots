"""Download all parrot (order Psittaciformes) observations inside the study bbox
from the iNaturalist API. Observer identity is deliberately NOT stored.

API docs: https://api.inaturalist.org/v1/docs/  (be gentle: <= 1 req/s)
"""
from __future__ import annotations

import csv

from _common import BBOX, RAW, get_json, record

API = "https://api.inaturalist.org/v1"


def main():
    taxa = get_json(f"{API}/taxa", {"q": "Psittaciformes", "rank": "order"})
    order = next(t for t in taxa["results"] if t["name"] == "Psittaciformes")
    params = {
        "taxon_id": order["id"],
        "swlat": BBOX["south"], "swlng": BBOX["west"],
        "nelat": BBOX["north"], "nelng": BBOX["east"],
        "per_page": 200, "order": "asc", "order_by": "id",
        "verifiable": "any",
    }
    rows, id_above = [], 0
    while True:
        page = get_json(f"{API}/observations", {**params, "id_above": id_above})
        res = page["results"]
        if not res:
            break
        for o in res:
            loc = o.get("location") or ","
            lat, lon = (loc.split(",") + [""])[:2]
            t = o.get("taxon") or {}
            rows.append({
                "inat_id": o["id"],
                "observed_on": o.get("observed_on") or "",
                "time_observed_at": o.get("time_observed_at") or "",
                "lat": lat, "lon": lon,
                "positional_accuracy_m": o.get("positional_accuracy") or "",
                "obscured": o.get("obscured"),
                "geoprivacy": o.get("geoprivacy") or "",
                "taxon_geoprivacy": o.get("taxon_geoprivacy") or "",
                "quality_grade": o.get("quality_grade"),
                "taxon_id": t.get("id", ""),
                "taxon_name": t.get("name", ""),
                "taxon_rank": t.get("rank", ""),
                "common_name": t.get("preferred_common_name", ""),
                "license_code": o.get("license_code") or "",
                "captive": o.get("captive"),
            })
        id_above = res[-1]["id"]
        print(f"  {len(rows)} rows (id_above={id_above})", flush=True)
    out = RAW / "inat_psittaciformes.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    record(out, "iNaturalist API v1 /observations", f"{API}/observations",
           "Per-record (license_code column; CC0/CC-BY/CC-BY-NC or none). "
           "Only id/date/location/taxon/licence stored; no observer identity.",
           notes=f"taxon_id={order['id']} (Psittaciformes), bbox={BBOX}, verifiable=any",
           n_rows=len(rows))


if __name__ == "__main__":
    main()
