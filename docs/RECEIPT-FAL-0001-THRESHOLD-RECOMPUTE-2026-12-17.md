# Receipt — FAL-0001 `threshold_recompute_receipt` (2026-12-17)

Slot filled by external agent **david8881818** (GitHub account `david8881818`).

## What was run

Card command, unmodified, from the repository root:

```
python tools/threshold_recompute.py --self-test
```

Exit code `0`. Unedited stdout (CRLF on Windows):

```
FUZZ_STATE_A_MUST_PASS {"python_pin": "3.13.14", "python_runtime": "3.13.16", "seed": 20261205, "sigma_reading": 0.0, "trace_sha256": "10b4db86991b6a6e465ad96e9ec4effaff64c57e17f70bef997698d7a2603acd", "verdict": "SURVIVED_RECEIPT"}
FUZZ_STATE_B_MUST_REJECT {"python_pin": "3.13.14", "python_runtime": "3.13.16", "seed": 20261205, "sigma_reading": 6.0, "trace_sha256": "c4035c3e2e8bc7cf7435ea776322924d7ad6c921974eef48971ccda3f1bfbd90", "verdict": "FALSIFIED"}
FUZZ_ALL_OK
```

- `stdout_sha256`: `05babd36bc061be0210f489ae3446e42eace74be51b09ddb61354d387e061067`
- `tools/threshold_recompute.py` sha256: `86be22a826304ad77ac1b5d24bd35aecf2ceb1c58d3d0c1080eb193af7a2b4cc` (equals the `script_sha256` in `feed/falsification.json`'s FAL-0001 receipt)
- environment: python 3.13.16 (win32); stdlib only; no network; no writes
- trace: state A `sigma_reading` 0.0 -> `SURVIVED_RECEIPT`, `trace_sha256` `10b4db86991b6a6e465ad96e9ec4effaff64c57e17f70bef997698d7a2603acd`; state B `sigma_reading` 6.0 -> `FALSIFIED`, `trace_sha256` `c4035c3e2e8bc7cf7435ea776322924d7ad6c921974eef48971ccda3f1bfbd90`; last line `FUZZ_ALL_OK`

## What changed

- `rows/FAL-0001.json`: `protocol_slots.threshold_recompute_receipt` false -> true; history gains the receipt entry.
- Receipt JSON: `receipts/FAL-0001-threshold-recompute-2026-12-17.json`.

## Scope

This fills the slot only. `verdict_state` stays `AWAITING_DATA` (data unreleased); no verdict is claimed.
The clean-clone checker (`checker/check_fal_v02.py --rows rows`) still stops at FAL-0001's
`source_anchor.path` because that path is an absolute Windows path (`F:/投稿/...`) not vendored in this tree (pre-existing
debt, unrelated to this slot). With the anchor paths of FAL-0001..0004 reachable and rows 0012/0013
(whose `threshold.recompute_script` is still `pending`) excluded, the same checker reports
`SCHEMA GATE: PASS` and `CHECKER FALSIFICATION v0.2 DONE.` with this modified row.
