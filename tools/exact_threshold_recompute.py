#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""exact_threshold_recompute.py — audit of the FAL veto rule at the exact boundary.

The frozen rule (tools/threshold_recompute.py, verbatim):

    |observed - predicted| / sigma_measured >= sigma_threshold  -> FALSIFIED
    otherwise                                                   -> SURVIVED_RECEIPT

The pinned implementation evaluates that expression in binary floating point and
compares the unrounded float.  At a reading that is exactly equal to the
threshold, the float expression can land one ulp *below* it, and the row then
returns SURVIVED_RECEIPT instead of FALSIFIED.  Every FAL row inherits this
because they all share the one recompute script.

What this tool does
-------------------
1. Builds a case library of 30 cases whose reading is EXACTLY the threshold 5.0
   (constructed in decimal, so the exact value is 5 by construction, not by
   rounding), plus 10 control cases strictly off the boundary (4.9 and 5.1).
2. Runs the pinned implementation on each case as the pinned script does — the
   same function the CLI calls, floats and all — and records its verdict.
3. Computes the same verdict in exact rational arithmetic from the decimal
   strings (fractions.Fraction(decimal_string) is exact for terminating
   decimals), and records it.
4. Reports every case where the two verdicts differ.

A difference is an implementation-layer leak in the court's own veto, not a
disagreement about physics: Judgment 0's discipline is that truth decisions are
discrete and exact, and floats are evidence-channel only.  A leaked veto can
only ever be *too lenient* at the boundary (a false SURVIVED), which is the
direction that lets a falsified prophecy survive.

Exit codes
----------
0  audit completed and at least one misjudgement was reproduced (defect present)
3  audit completed, zero misjudgements (defect not reproducible on this host)
2  the pinned module could not be imported, or case construction failed

Pinned environment: python3 >= 3.8, stdlib only, no network, no writes.
"""
import hashlib
import importlib.util
import json
import os
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
PINNED = os.path.join(HERE, "threshold_recompute.py")

THRESHOLD = Decimal("5.0")
getcontext().prec = 40


def load_pinned():
    if not os.path.exists(PINNED):
        print("ERROR pinned module not found: %s" % PINNED)
        return None
    spec = importlib.util.spec_from_file_location("threshold_recompute", PINNED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dec(x):
    """Canonical decimal string for a Decimal, without exponent notation."""
    s = format(x.normalize(), "f")
    if "." not in s:
        s += ".0"
    return s


def build_cases():
    """30 exact-boundary cases (reading == 5.0) + 10 off-boundary controls."""
    boundaries = []
    sigmas = ["0.04", "0.12", "0.4", "0.02", "0.08", "0.16", "0.25", "0.5", "1.5",
              "3.0", "0.09", "0.11", "0.13", "0.17", "0.21", "0.23", "0.27", "0.29",
              "0.31", "0.33", "0.37", "0.39", "0.41", "0.43", "0.47", "0.49",
              "0.51", "0.6", "0.7", "0.9"]
    preds = ["0.1", "-0.3", "0.0", "2.3", "-1.7", "10.1", "-3.2", "0.7", "5.5", "0.9"]
    for i, s in enumerate(sigmas):
        sD = Decimal(s)
        pD = Decimal(preds[i % len(preds)])
        oD = pD + THRESHOLD * sD                       # exact: reading == 5
        boundaries.append((dec(oD), dec(pD), dec(sD), "5.0", "boundary"))

    controls = []
    sig = ["0.04", "0.12", "0.4", "2.0", "5.0"]
    for i, s in enumerate(sig):
        sD = Decimal(s)
        pD = Decimal("0.1")
        lo = pD + Decimal("4.9") * sD                  # strictly inside: SURVIVED
        hi = pD + Decimal("5.1") * sD                  # strictly outside: FALSIFIED
        controls.append((dec(lo), dec(pD), dec(sD), "5.0", "control-inside"))
        controls.append((dec(hi), dec(pD), dec(sD), "5.0", "control-outside"))
    return boundaries + controls


def exact_verdict(o, p, s, t):
    reading = abs(F(o) - F(p)) / F(s)
    return reading, reading >= F(t)


def main():
    mod = load_pinned()
    if mod is None:
        return 2

    cases = build_cases()
    rows = []
    misjudged = 0
    for (o, p, s, t, kind) in cases:
        rec = mod.recompute({"observed": float(o), "predicted": float(p),
                             "sigma_measured": float(s), "sigma_threshold": float(t)})
        fl_reading = abs(float(o) - float(p)) / float(s)
        ex_reading, ex_fals = exact_verdict(o, p, s, t)
        fl_fals = rec["verdict"] == "FALSIFIED"
        bad = fl_fals != ex_fals
        if bad:
            misjudged += 1
            print("MISJUDGE %s observed=%s predicted=%s sigma=%s threshold=%s "
                  "exact_reading=%s float_reading=%r exact=%s float=%s"
                  % (kind, o, p, s, t, ex_reading, fl_reading,
                     "FALSIFIED" if ex_fals else "SURVIVED_RECEIPT",
                     rec["verdict"]))
        rows.append({"kind": kind, "observed": o, "predicted": p, "sigma": s,
                     "threshold": t, "exact_reading": str(ex_reading),
                     "float_reading": repr(fl_reading),
                     "exact_verdict": "FALSIFIED" if ex_fals else "SURVIVED_RECEIPT",
                     "pinned_verdict": rec["verdict"], "misjudged": bad})

    n_boundary = sum(1 for r in rows if r["kind"] == "boundary")
    n_control = sum(1 for r in rows if r["kind"].startswith("control"))
    control_bad = sum(1 for r in rows if r["kind"].startswith("control") and r["misjudged"])
    boundary_bad = sum(1 for r in rows if r["kind"] == "boundary" and r["misjudged"])

    print("SUMMARY cases=%d boundary=%d controls=%d misjudged=%d "
          "boundary_misjudged=%d control_misjudged=%d"
          % (len(rows), n_boundary, n_control, misjudged, boundary_bad, control_bad))

    trace = {
        "rule": "|observed-predicted|/sigma_measured >= sigma_threshold",
        "threshold": "5.0",
        "cases": len(rows),
        "boundary_cases": n_boundary,
        "control_cases": n_control,
        "misjudged": misjudged,
        "boundary_misjudged": boundary_bad,
        "control_misjudged": control_bad,
        "pinned_module_sha256": hashlib.sha256(open(PINNED, "rb").read()).hexdigest(),
        "cases_digest": hashlib.sha256(
            json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
    }
    th = hashlib.sha256(json.dumps(trace, sort_keys=True,
                                   separators=(",", ":")).encode()).hexdigest()
    print("OK exact-veto-audit cases=%d misjudged=%d boundary_misjudged=%d "
          "control_misjudged=%d" % (len(rows), misjudged, boundary_bad, control_bad))
    print("trace_sha256=%s" % th)
    if control_bad:
        print("NOTE controls are also misjudged: the defect is not boundary-only")
    return 0 if misjudged else 3


if __name__ == "__main__":
    sys.exit(main())
