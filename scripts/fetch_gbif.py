"""Download parrot occurrences (order Psittaciformes) in the study bbox from GBIF.

GBIF republishes the eBird Basic Dataset as the "eBird Observation Dataset" (EOD,
CC BY 4.0), so this is the licence-clean way to use eBird records without
redistributing the restricted raw EBD. Recorder names are NOT stored.
"""
from __future__ import annotations

import csv

from _common import BBOX, RAW, get_json, record

API = "https://api.gbif.org/v1"
FIELDS = ["gbifID", "datasetKey", "datasetName", "publishingOrgKey", "basisOfRecord",
          "eventDate", "eventTime", "year", "month", "day", "decimalLatitude", "decimalLongitude",
          "coordinateUncertaintyInMeters", "species", "scientificName", "taxonKey",
          "individualCount", "occurrenceStatus", "license", "samplingProtocol",
          "eventID", "establishmentMeans"]


def main():
    match = get_json(f"{API}/species/match", {"name": "Psittaciformes", "rank": "ORDER", "strict": "true"})
    order_key = match["orderKey"]
    base = {
        "orderKey": order_key,
        "decimalLatitude": f"{BBOX['south']},{BBOX['north']}",
        "decimalLongitude": f"{BBOX['west']},{BBOX['east']}",
        "hasCoordinate": "true",
        "limit": 300,
    }
    rows = []
    for year in range(1970, 2027):
        offset = 0
        while True:
            page = get_json(f"{API}/occurrence/search", {**base, "year": year, "offset": offset}, pause=0.3)
            for o in page["results"]:
                rows.append({k: o.get(k, "") for k in FIELDS})
            offset += len(page["results"])
            if page.get("endOfRecords") or not page["results"]:
                break
            if offset >= 99_700:
                raise SystemExit(f"year {year} exceeds GBIF paging limit; split further")
        print(f"  {year}: total {len(rows)}", flush=True)
    out = RAW / "gbif_psittaciformes.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    record(out, "GBIF occurrence search API", f"{API}/occurrence/search",
           "Per-record (license column). eBird Observation Dataset records are CC BY 4.0; "
           "cite GBIF.org and the eBird Observation Dataset (doi:10.15468/aomfnb).",
           notes=f"orderKey={order_key} (Psittaciformes), bbox={BBOX}, hasCoordinate=true",
           n_rows=len(rows))


if __name__ == "__main__":
    main()
