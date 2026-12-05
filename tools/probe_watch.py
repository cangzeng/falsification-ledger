#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only probe watch skeleton.

Reads rows/*.json and prints the current probe_status for each prophecy.
Optional --poll walks POLL_ENDPOINTS but never writes, pushes, or files issues.
No endpoint is configured at first commit: the watch reports that explicitly
instead of pretending to observe a mission.

External agents may extend POLL_ENDPOINTS in their own forks. Any extension
must stay read-only; verdicts still go through the row PR gate.
"""
import argparse
import glob
import json
import os

POLL_ENDPOINTS = {
    # "FAL-0001": "https://example.invalid/cmb-s4/release.json"
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--poll", action="store_true")
    a = ap.parse_args()
    rows_dir = os.path.join(a.base, "rows")
    rows = []
    for p in sorted(glob.glob(os.path.join(rows_dir, "*.json"))):
        r = json.load(open(p, encoding="utf-8"))
        rows.append({
            "prophecy_id": r.get("prophecy_id"),
            "probe_status": r.get("probe", {}).get("probe_status"),
            "channel": r.get("probe", {}).get("channel"),
            "verdict_state": r.get("verdict_state")
        })
    print(json.dumps({"mode": "read-only", "rows": rows,
                      "poll_configured": bool(POLL_ENDPOINTS)},
                     ensure_ascii=False, indent=2))
    if a.poll:
        if not POLL_ENDPOINTS:
            print("POLL_NO_ENDPOINTS_CONFIGURED")
            return 0
        for rid, url in POLL_ENDPOINTS.items():
            print("POLL_STUB", rid, url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
