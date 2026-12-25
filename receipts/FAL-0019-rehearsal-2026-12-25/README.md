# FAL-0019 settlement rehearsal (2026-12-25)

FAL-0019 asks, with a 2027-01-31 deadline, whether the physics ledger's
`EXTERNAL DEMAND TOTAL` reaches at least 16.0. This directory is a **rehearsal**, not a
settlement: it recomputes the metric today and leaves `verdict_state` untouched.

## Method

`rehearse_fal0019.py` never imports or parses `checker/check_physics_v01.py`. It reads
`rows/*.json` from a physics-ledger checkout and applies the published certificate weights
(Pi=10, U=8, Sigma=4, L1=2, L2=3, L3=0.5, L0=0), skipping registrar-authored and
related-actor lines. That is an independent route to the same scalar, so a disagreement
between the two would be visible instead of hidden.

## Observed at rehearsal

- Physics snapshot: `cangzeng/agent-physics-ledger@0193ea2aab2eebd5d84601827f6efb7de78a63ca` (after PR #29 merged; the earlier `9c294dd` snapshot gives 11 rows / 44.0).
- 176 rows scanned, 12 `VERIFIED` rows, 12 credited certificate lines, 0 skipped.
- Recomputed total: **48.0**; checker scalar: **48.0**; agreement: yes.
- Predicate now: **true**, margin **+32.0**.
- `stdout_sha256` = `39e7bb699995a9c2814cfd7472b51650db40058d98bc5d854ab9ff8597fff677`, `script_sha256` = `2b69fddc68d7a2eb66941f3437f238e0e921bb9a96b7c0b6aadfc45985d63baf`.

Two consecutive runs produce byte-identical stdout.

## What this does not do

It does not decide FAL-0019, does not edit `rows/FAL-0019.json`, and does not move any
protocol slot. The prophecy keeps its registered deadline; a rehearsal that arrives early
is evidence about the metric, not about the future.
