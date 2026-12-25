#!/usr/bin/env python3
"""FAL-0019 settlement rehearsal -- independent recomputation of the physics ledger's
EXTERNAL DEMAND TOTAL from the row files alone.

What this script does NOT do: it does not import, call, or parse the output of
`checker/check_physics_v01.py`.  It reads `rows/*.json` and applies the published
certificate weights from the physics rulebook port (Pi=10, U=8, Sigma=4, L1=2, L2=3,
L3=0.5, L0=0), skipping certificates issued by the registrar and by actors listed in
`registry/related-actors.json`.  The scalar printed by the checker is used only as a
cross-check in the receipt, never as an input here.

Output is deterministic: no timestamps, no absolute paths, rows sorted by row_id.
"""
import argparse
import json
import os
import sys

WEIGHTS = {"Pi": 10.0, "U": 8.0, "Sigma": 4.0, "L1": 2.0, "L2": 3.0, "L3": 0.5, "L0": 0.0}
REGISTRAR = "registrar"


def load_rows(root):
    rows = []
    d = os.path.join(root, "rows")
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(d, name), encoding="utf-8") as f:
            rows.append(json.load(f))
    return rows


def load_related(root):
    p = os.path.join(root, "registry", "related-actors.json")
    if not os.path.exists(p):
        return frozenset()
    with open(p, encoding="utf-8") as f:
        return frozenset(json.load(f)["actors"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phy-root", required=True, help="checkout of agent-physics-ledger")
    args = ap.parse_args()
    root = args.phy_root
    rows = load_rows(root)
    related = load_related(root)
    print("PHY DEMAND RECOMPUTE (FAL-0019 rehearsal)")
    print("rows_scanned=%d" % len(rows))
    verified = [r for r in rows if r["certificate_status"]["state"] == "VERIFIED"]
    print("verified_rows=%d" % len(verified))
    total = 0.0
    credited = 0
    skipped = []
    for r in verified:
        cs = r["certificate_status"]
        for c in cs.get("certificates") or []:
            ctype = c.get("type") or c.get("class")
            w = WEIGHTS.get(ctype, 0.0)
            actor = c.get("closure_actor") or cs.get("closure_actor")
            issuer = c.get("issuer") or actor
            if actor == REGISTRAR or issuer == REGISTRAR:
                skipped.append((r["row_id"], ctype, "registrar-authored"))
                continue
            if actor in related:
                skipped.append((r["row_id"], ctype, "related-actor"))
                continue
            total += w
            credited += 1
            print("CREDIT %s %s %.1f %s" % (r["row_id"], ctype, w, actor))
    print("certificate_lines_credited=%d" % credited)
    print("skipped_lines=%d" % len(skipped))
    for s in skipped:
        print("SKIP %s %s %s" % s)
    print("recomputed_external_demand_total=%.1f" % total)
    print("predicate=EXTERNAL_DEMAND_TOTAL >= 16.0 at 2027-01-31T23:59:59Z")
    print("predicate_now=%s" % ("yes" if total >= 16.0 else "no"))
    print("margin=%.1f" % (total - 16.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())