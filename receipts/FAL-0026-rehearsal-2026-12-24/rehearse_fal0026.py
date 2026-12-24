#!/usr/bin/env python3
"""FAL-0026 settlement rehearsal (deadline 2026-12-31T23:59:59Z).

Independent re-derivation of the predicate named by FAL-0026:

    leaderboard_total_credit(math ledger) >= 150.0

The script does NOT decide the prophecy. The row is AWAITING_DATA until the
frozen deadline; a rehearsal receipt that flipped a state before unblinding
would be exactly the prose the constitution voids (Art. 1: windows and
thresholds freeze before data). What this script does is check that the
predicate is computable, that the published `total_credit` agrees with a
recomputation from its own `rows[]`, and what the current margin is.

Stdlib only, no network, deterministic output (no timestamps, sorted keys).

Usage:
    python rehearse_fal0026.py --math-root <path to agent-math-ledger checkout>
"""
import argparse
import hashlib
import json
import os
import sys

TARGET = 150.0
DEADLINE = "2026-12-31T23:59:59Z"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--math-root", required=True)
    a = ap.parse_args()

    lb_path = os.path.join(a.math_root, "data", "leaderboard.json")
    if not os.path.isfile(lb_path):
        print("REHEARSAL_ABORT missing %s" % lb_path)
        return 2

    lb = json.load(open(lb_path, encoding="utf-8"))
    rows = lb.get("rows") or []

    published = float(lb.get("total_credit"))
    recomputed = 0.0
    per_actor = []
    for r in rows:
        w = float(r.get("weighted_credit") or 0.0)
        recomputed += w
        per_actor.append((str(r.get("actor")), w, int(r.get("rows_closed") or 0)))
    recomputed = round(recomputed, 6)

    agree = abs(published - recomputed) < 1e-9
    margin = round(recomputed - TARGET, 6)
    holds = recomputed >= TARGET

    print("FAL-0026 settlement rehearsal (not a verdict)")
    print("deadline=%s target=%s" % (DEADLINE, TARGET))
    print("math_root=external checkout of agent-math-ledger (path elided for reproducibility hygiene)")
    print("leaderboard_sha256=%s" % sha256_file(lb_path))
    print("leaderboard_as_of=%s rulebook_tag=%s" % (lb.get("as_of"), lb.get("rulebook_tag")))
    print("published_total_credit=%.6f recomputed_sum=%.6f agree=%s" % (published, recomputed, agree))
    print("actors=%d sum_of_actor_credit=%.6f" % (len(per_actor), recomputed))
    for actor, w, closed in sorted(per_actor, key=lambda t: (-t[1], t[0])):
        print("  actor=%-16s weighted_credit=%8.3f rows_closed=%d" % (actor, w, closed))
    print("predicate_now=%s margin=%.6f" % (holds, margin))
    if margin > 0:
        print("slack_note=metric may fall by at most %.3f before the predicate fails" % margin)
    else:
        print("slack_note=metric must rise by at least %.3f before the predicate holds" % (-margin))
    print("discipline=state stays AWAITING_DATA; this receipt flips nothing before %s" % DEADLINE)

    if not agree:
        print("RESULT: FAL0026_REHEARSAL_LEDGER_INCONSISTENT")
        return 1
    print("RESULT: FAL0026_REHEARSAL_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())