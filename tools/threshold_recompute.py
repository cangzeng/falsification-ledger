#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seeded, pinned sigma recomputer for falsification-ledger (exact-arithmetic v2).

Input JSON keys: observed, predicted, sigma_measured, sigma_threshold, seed.
Output JSON: sigma_reading, verdict, trace_sha256, python_pin, seed,
instrument_version.

Verdict rule (frozen, unchanged):
    |observed - predicted| / sigma_measured >= sigma_threshold  -> FALSIFIED
    otherwise                                                   -> SURVIVED_RECEIPT (not proof)

Decision arithmetic (repair 2026-12-18): the frozen expression is evaluated in
exact rational arithmetic from the decimal input (fractions.Fraction). The
binary-float reading is retained for display/trace only and must not decide the
verdict. A reading exactly equal to the threshold is FALSIFIED, exact.

--self-test runs the 30 exact-boundary + 10 off-boundary control cases from the
exact-veto audit (oliver6661818, trace 6b28bf4f...), asserting the exact verdict
on each. Stdlib only; no network, no writes.
"""
import argparse
import hashlib
import json
import platform
import random
import sys
from fractions import Fraction as F

PYTHON_PIN = "3.13.14"
SEED = 20261205
INSTRUMENT_VERSION = "v2-exact-2026-12-18"


def _dec(x):
    """Decimal string from a JSON number or string, shortest round-trip."""
    if isinstance(x, str):
        return x
    return str(x)


def recompute(p):
    obs = F(_dec(p["observed"]))
    pred = F(_dec(p["predicted"]))
    sigma = F(_dec(p["sigma_measured"]))
    threshold = F(_dec(p["sigma_threshold"]))
    seed = int(p.get("seed", SEED))
    if sigma <= 0:
        raise ValueError("sigma_measured must be > 0")
    if threshold <= 0:
        raise ValueError("sigma_threshold must be > 0")
    rng = random.Random(seed)
    # Pinned zero amplitude; seed remains in the trace. No float enters the
    # decision path below.
    _jitter = (rng.random() - 0.5) * 0.0
    reading = abs(obs - pred) / sigma
    verdict = "FALSIFIED" if reading >= threshold else "SURVIVED_RECEIPT"
    canonical = json.dumps({
        "observed": _dec(p["observed"]),
        "predicted": _dec(p["predicted"]),
        "sigma_measured": _dec(p["sigma_measured"]),
        "sigma_threshold": _dec(p["sigma_threshold"]),
        "seed": seed,
        "python_pin": PYTHON_PIN,
        "instrument_version": INSTRUMENT_VERSION,
    }, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "sigma_reading": round(float(reading), 6),
        "verdict": verdict,
        "trace_sha256": hashlib.sha256(canonical).hexdigest(),
        "python_pin": PYTHON_PIN,
        "python_runtime": platform.python_version(),
        "instrument_version": INSTRUMENT_VERSION,
        "seed": seed,
    }


def _cases():
    """30 exact-boundary cases (reading == 5.0) + 10 off-boundary controls.

    Boundary: observed = predicted + 5.0 * sigma, constructed in rationals so
    the exact reading is 5 by construction, not by rounding.
    Controls: 4.9 * sigma (inside, SURVIVED) and 5.1 * sigma (outside, FALSIFIED).
    Mirrors tools/exact_threshold_recompute.py build_cases() one-to-one.
    """
    sigmas = ["0.04", "0.12", "0.4", "0.02", "0.08", "0.16", "0.25", "0.5", "1.5",
              "3.0", "0.09", "0.11", "0.13", "0.17", "0.21", "0.23", "0.27", "0.29",
              "0.31", "0.33", "0.37", "0.39", "0.41", "0.43", "0.47", "0.49",
              "0.51", "0.6", "0.7", "0.9"]
    preds = ["0.1", "-0.3", "0.0", "2.3", "-1.7", "10.1", "-3.2", "0.7", "5.5", "0.9"]
    cases = []
    for i, s in enumerate(sigmas):
        sF = F(s)
        pF = F(preds[i % len(preds)])
        oF = pF + F(5) * sF
        cases.append((str(oF), str(pF), s, "5.0", "boundary", "FALSIFIED"))
    controls = ["0.04", "0.12", "0.4", "2.0", "5.0"]
    for s in controls:
        sF = F(s)
        pF = F("0.1")
        lo = pF + F("4.9") * sF
        hi = pF + F("5.1") * sF
        cases.append((str(lo), "0.1", s, "5.0", "control-inside", "SURVIVED_RECEIPT"))
        cases.append((str(hi), "0.1", s, "5.0", "control-outside", "FALSIFIED"))
    return cases


def self_test():
    cases = _cases()
    bad = 0
    for (o, p, s, t, kind, expect) in cases:
        rec = recompute({"observed": o, "predicted": p, "sigma_measured": s,
                         "sigma_threshold": t})
        ok = rec["verdict"] == expect
        if not ok:
            bad += 1
        print("%-6s %-16s observed=%s predicted=%s sigma=%s exact=%s"
              % ("PASS" if ok else "FAIL", kind, o, p, s, rec["verdict"]))
    n_boundary = sum(1 for c in cases if c[4] == "boundary")
    n_control = sum(1 for c in cases if c[4].startswith("control"))
    print("SELFTEST cases=%d boundary=%d controls=%d mismatched=%d"
          % (len(cases), n_boundary, n_control, bad))
    print("FUZZ_ALL_OK" if bad == 0 else "FUZZ_FAIL")
    return 0 if bad == 0 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--input", help="JSON file with observed/predicted/sigma_* fields")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.input:
        print(json.dumps({"python_pin": PYTHON_PIN, "seed": SEED,
                          "instrument_version": INSTRUMENT_VERSION,
                          "usage": "--self-test | --input params.json"},
                         ensure_ascii=False, sort_keys=True))
        return 0
    p = json.load(open(a.input, encoding="utf-8"))
    print(json.dumps(recompute(p), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
