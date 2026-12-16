"""Download the photos listed in data/photos/selected.json at display size into
figures/photos/, and record source, licence and SHA-256 for each."""
from __future__ import annotations

import hashlib
import json
import sys

from _common import ROOT, SESSION

SEL = ROOT / "data" / "photos" / "selected.json"
OUT = ROOT / "figures" / "photos"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    items = json.loads(SEL.read_text())
    bad = 0
    for it in items:
        r = SESSION.get(it["download_url"], timeout=120)
        if r.status_code != 200:
            print("FAIL", r.status_code, it["download_url"], flush=True)
            bad += 1
            continue
        p = OUT / it["file"]
        p.write_bytes(r.content)
        it["sha256"] = hashlib.sha256(r.content).hexdigest()
        print("ok", it["file"], len(r.content), flush=True)
    SEL.write_text(json.dumps(items, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
