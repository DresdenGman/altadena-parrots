"""Shared helpers for the data-fetch scripts: polite HTTP + provenance manifest."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST = RAW / "MANIFEST.json"
RAW.mkdir(parents=True, exist_ok=True)

# Study window: Pasadena, Altadena, South Pasadena, San Marino, Temple City,
# Sierra Madre and the Eaton Fire footprint (WGS84 degrees).
BBOX = {"south": 34.08, "west": -118.22, "north": 34.24, "east": -118.02}

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "altadena-parrots research script (github.com)"


def get_json(url: str, params: dict | None = None, tries: int = 5, pause: float = 1.0):
    for i in range(tries):
        r = SESSION.get(url, params=params, timeout=120)
        if r.status_code == 200:
            time.sleep(pause)
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(5 * (i + 1))
            continue
        r.raise_for_status()
    r.raise_for_status()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(path: Path, source: str, url: str, license_: str, notes: str = "", **extra):
    """Append/replace one entry in data/raw/MANIFEST.json."""
    RAW.mkdir(parents=True, exist_ok=True)
    m = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    m[path.name] = {
        "source": source,
        "url": url,
        "license": license_,
        "retrieved_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "notes": notes,
        **extra,
    }
    MANIFEST.write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
