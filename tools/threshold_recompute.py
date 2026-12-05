#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seeded, pinned sigma recomputer for falsification-ledger.

Input JSON keys: observed, predicted, sigma_measured, sigma_threshold, seed.
Output JSON: sigma_reading, verdict, trace_sha256, python_pin, seed.

Verdict rule (frozen): |observed - predicted| / sigma_measured >= sigma_threshold
  -> FALSIFIED
  otherwise -> SURVIVED_RECEIPT (not proof)

--self-test runs two fuzz states: a must-pass case and a perturbed must-reject case.
Stdlib only; no network, no writes.
"""
import argparse
import hashlib
import json
import platform
import random
import sys

PYTHON_PIN = "3.13.14"
SEED = 20261205


def recompute(p):
    observed = float(p["observed"])
    predicted = float(p["predicted"])
    sigma = float(p["sigma_measured"])
    threshold = float(p["sigma_threshold"])
    seed = int(p.get("seed", SEED))
    if sigma <= 0:
        raise ValueError("sigma_measured must be > 0")
    if threshold <= 0:
        raise ValueError("sigma_threshold must be > 0")
    rng = random.Random(seed)
    jitter = (rng.random() - 0.5) * 0.0  # pinned zero amplitude; seed is still in the trace
    reading = abs(observed - predicted + jitter) / sigma
    verdict = "FALSIFIED" if reading >= threshold else "SURVIVED_RECEIPT"
    canonical = json.dumps({
        "observed": observed, "predicted": predicted,
        "sigma_measured": sigma, "sigma_threshold": threshold,
        "seed": seed, "python_pin": PYTHON_PIN
    }, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "sigma_reading": round(reading, 6),
        "verdict": verdict,
        "trace_sha256": hashlib.sha256(canonical).hexdigest(),
        "python_pin": PYTHON_PIN,
        "python_runtime": platform.python_version(),
        "seed": seed
    }


def self_test():
    base = {
        "observed": 0.0, "predicted": 0.0, "sigma_measured": 1.0,
        "sigma_threshold": 5.0, "seed": SEED
    }
    passed = recompute(base)
    perturbed = dict(base)
    perturbed["observed"] = 6.0
    rejected = recompute(perturbed)
    ok = (passed["verdict"] == "SURVIVED_RECEIPT" and
          rejected["verdict"] == "FALSIFIED" and
          passed["sigma_reading"] == 0.0 and
          rejected["sigma_reading"] >= 5.0)
    print("FUZZ_STATE_A_MUST_PASS", json.dumps(passed, ensure_ascii=False, sort_keys=True))
    print("FUZZ_STATE_B_MUST_REJECT", json.dumps(rejected, ensure_ascii=False, sort_keys=True))
    print("FUZZ_ALL_OK" if ok else "FUZZ_FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--input", help="JSON file with observed/predicted/sigma_* fields")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.input:
        print(json.dumps({"python_pin": PYTHON_PIN, "seed": SEED,
                          "usage": "--self-test | --input params.json"},
                         ensure_ascii=False, sort_keys=True))
        return 0
    p = json.load(open(a.input, encoding="utf-8"))
    print(json.dumps(recompute(p), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
