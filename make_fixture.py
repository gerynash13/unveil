#!/usr/bin/env python3
"""
make_fixture.py - turn the analysis script's cached Overpass data into an offline
dataset for the Unveil app.

WHY
    The public Overpass server is shared and sometimes slow or unreachable. While you
    are fixing bugs you want the app to behave the same way every time, so we feed it
    saved data instead. (Senior habit: don't let a flaky dependency decide whether
    your test run works.)

USAGE (run it in the same folder as tier_analysis.py and your kobe.json cache)
    python3 make_fixture.py --cache kobe.json --out fog-explorer/src/fixtures/kobe-places.json

The output is a JSON list in the SAME shape overpassService.normalizePlace() returns:
    {"id": "node/123", "lat": 34.69, "lng": 135.19, "name": "...", "type": "shrine", "tags": {...}}
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tier_analysis import Place, dedupe, parse_elements


def to_app_place(place: Place) -> dict:
    """Same keys the app already uses. `type` is our classified kind ("shrine", "cafe"...),
    which the app's emoji map and quest filter already understand."""
    return {
        "id": place.key,  # "node/123": unique across nodes and ways
        "lat": place.lat,
        "lng": place.lng,
        "name": place.name,
        "type": place.kind,
        "tags": place.tags,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an offline places fixture for the app.")
    parser.add_argument("--cache", default="kobe.json", help="cache file written by tier_analysis.py")
    parser.add_argument("--out", default="src/fixtures/kobe-places.json")
    args = parser.parse_args()

    elements = json.loads(Path(args.cache).read_text(encoding="utf-8"))["elements"]
    places = [p for p in dedupe(parse_elements(elements)) if p.name]  # the app skips unnamed places

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([to_app_place(p) for p in places], ensure_ascii=False),
                   encoding="utf-8")
    print(f"wrote {len(places)} named places to {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()