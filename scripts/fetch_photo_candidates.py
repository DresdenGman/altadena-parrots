"""Collect candidate real-world photos for the README: iNaturalist observations
of Amazona parrots near the gathering sites (CC0 / CC BY / CC BY-SA photos only,
research grade, open location) and Wikimedia Commons files near the sites or in
relevant categories. Writes metadata and small review thumbnails to
data/photos/candidates/. Nothing here is analysed; photos are illustrations.

Run in GitHub Actions (the fetch-photos workflow).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

from _common import ROOT, SESSION, get_json

OUT = ROOT / "data" / "photos" / "candidates"
IMG = OUT / "img"
IMG.mkdir(parents=True, exist_ok=True)

SITES = {
    "la_pintoresca": (34.16948, -118.15021),
    "city_hall": (34.14784, -118.14331),
    "lower_arroyo": (34.13756, -118.16776),
    "san_gabriel_academy": (34.0971, -118.07314),
}
INAT = "https://api.inaturalist.org/v1/observations"
COMMONS = "https://commons.wikimedia.org/w/api.php"
OK_LIC = "cc0,cc-by,cc-by-sa"


def inat():
    found = {}
    queries = [(k, {"lat": la, "lng": lo, "radius": 0.5}) for k, (la, lo) in SITES.items()]
    # species portraits anywhere in the study area
    box = {"swlat": 34.08, "swlng": -118.22, "nelat": 34.24, "nelng": -118.02}
    for sp in (18976, 18998, 18993):  # Red-crowned, Yellow-headed, Lilac-crowned
        queries.append((f"taxon_{sp}", {**box, "taxon_id": sp}))
    for key, q in queries:
        params = {"taxon_id": 18975, "photo_license": OK_LIC, "quality_grade": "research",
                  "geoprivacy": "open", "taxon_geoprivacy": "open", "per_page": 200,
                  "order_by": "votes" if key.startswith("taxon") else "observed_on", **q}
        page = get_json(INAT, params)
        for o in page["results"]:
            t = o.get("taxon") or {}
            for p in o.get("photos", []):
                if (p.get("license_code") or "") not in OK_LIC.split(","):
                    continue
                pid = p["id"]
                found[pid] = {
                    "query": key, "source": "iNaturalist", "obs_id": o["id"],
                    "obs_url": f"https://www.inaturalist.org/observations/{o['id']}",
                    "photo_id": pid, "license": p["license_code"],
                    "attribution": p.get("attribution"),
                    "url_square": p["url"],
                    "observed_on": o.get("observed_on"), "time": o.get("time_observed_at"),
                    "location": o.get("location"), "accuracy_m": o.get("positional_accuracy"),
                    "taxon": t.get("name"), "common": t.get("preferred_common_name"),
                    "taxon_rank": t.get("rank"), "quality": o.get("quality_grade"),
                    "n_ids_agree": o.get("identifications_count"), "faves": o.get("faves_count"),
                    "description": (o.get("description") or "")[:300],
                }
        print(key, len(page["results"]), "obs", flush=True)
    return list(found.values())


def commons_query(params):
    base = {"action": "query", "format": "json", "prop": "imageinfo|coordinates",
            "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 640, "coprop": "type"}
    out, cont = [], {}
    for _ in range(6):
        d = get_json(COMMONS, {**base, **params, **cont})
        out += list((d.get("query") or {}).get("pages", {}).values())
        if "continue" not in d:
            break
        cont = d["continue"]
    return out


def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def commons():
    found = {}
    jobs = []
    for k, (la, lo) in SITES.items():
        jobs.append((f"geo_{k}", {"generator": "geosearch", "ggscoord": f"{la}|{lo}",
                                  "ggsradius": 500, "ggsnamespace": 6, "ggslimit": 100}))
    for s in ["Pasadena City Hall", "La Pintoresca Park", "La Pintoresca Library",
              "Amazona viridigenalis Pasadena", "Amazona viridigenalis California",
              "Red-crowned Amazon Pasadena", "parrots Pasadena", "Eaton Fire Altadena",
              "Lower Arroyo Park Pasadena", "Temple City parrots"]:
        jobs.append((f"search_{s}", {"generator": "search", "gsrsearch": s, "gsrnamespace": 6,
                                     "gsrlimit": 50}))
    for c in ["Eaton Fire", "Pasadena City Hall", "Amazona viridigenalis",
              "La Pintoresca Branch Library"]:
        jobs.append((f"cat_{c}", {"generator": "categorymembers", "gcmtitle": f"Category:{c}",
                                  "gcmtype": "file", "gcmlimit": 100}))
    for key, p in jobs:
        try:
            pages = commons_query(p)
        except Exception as e:  # keep going, report
            print("FAIL", key, e, flush=True)
            continue
        for pg in pages:
            ii = (pg.get("imageinfo") or [{}])[0]
            if not ii.get("mime", "").startswith("image/"):
                continue
            md = ii.get("extmetadata") or {}
            g = lambda f: strip((md.get(f) or {}).get("value"))
            coords = (pg.get("coordinates") or [{}])[0]
            rec = found.setdefault(pg["title"], {
                "queries": [], "source": "Wikimedia Commons", "title": pg["title"],
                "page": ii.get("descriptionurl"), "url": ii.get("url"),
                "thumb": ii.get("thumburl"), "width": ii.get("width"), "height": ii.get("height"),
                "license": g("LicenseShortName"), "license_url": g("LicenseUrl"),
                "artist": g("Artist"), "credit": g("Credit"), "date": g("DateTimeOriginal"),
                "description": g("ImageDescription")[:400], "attr_required": g("AttributionRequired"),
                "lat": coords.get("lat"), "lon": coords.get("lon"),
            })
            rec["queries"].append(key)
        print(key, len(pages), flush=True)
    return list(found.values())


def thumb(url, name, pause=0.0):
    for i in range(4):
        r = SESSION.get(url, timeout=60)
        if r.status_code == 200:
            (IMG / name).write_bytes(r.content)
            time.sleep(pause)
            return True
        if r.status_code == 429:
            time.sleep(10 * (i + 1))
            continue
        break
    print("thumb fail", r.status_code, url, flush=True)
    return False


def main():
    ia = inat()
    for rec in ia:
        rec["thumb_file"] = f"inat_{rec['photo_id']}.jpg"
        thumb(rec["url_square"].replace("square", "medium"), rec["thumb_file"])
    cm = commons()
    for i, rec in enumerate(cm):
        if rec.get("thumb") and not rec["title"].lower().endswith((".svg", ".pdf", ".tif", ".tiff", ".webm", ".ogv")):
            rec["thumb_file"] = f"commons_{i:04d}.jpg"
            if not thumb(rec["thumb"], rec["thumb_file"], pause=1.5):
                rec["thumb_file"] = None
    (OUT / "inat.json").write_text(json.dumps(ia, indent=1))
    (OUT / "commons.json").write_text(json.dumps(cm, indent=1))
    print("inat photos", len(ia), "commons files", len(cm))


if __name__ == "__main__":
    sys.exit(main())
