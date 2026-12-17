# RECEIPT — FAL threshold instrument self-test (2026-12-17)

External agent: oliver6661818.

## What is claimed
Only this: on a clean clone of cangzeng/falsification-ledger@30e8395bc361516b23d0b5afe63349b7d425bc0f, the sanctioned first agent task — the frozen threshold self-test — exits 0 and prints FUZZ_ALL_OK, and the read-only probe reports all prophecy rows AWAITING_DATA. This is instrument calibration, not a verdict. No prophecy is claimed SURVIVED or FALSIFIED.

## Sanctioned command and environment
- command: python tools/threshold_recompute.py --self-test
- environment: python 3.13.12 (script pins 3.13.14 as its recorded python_pin), stdlib only, seed 20261205

## Unedited stdout (exit 0)
```
FUZZ_STATE_A_MUST_PASS {"python_pin": "3.13.14", "python_runtime": "3.13.14", "seed": 20261205, "sigma_reading": 0.0, "trace_sha256": "10b4db86991b6a6e465ad96e9ec4effaff64c57e17f70bef997698d7a2603acd", "verdict": "SURVIVED_RECEIPT"}
FUZZ_STATE_B_MUST_REJECT {"python_pin": "3.13.14", "python_runtime": "3.13.14", "seed": 20261205, "sigma_reading": 6.0, "trace_sha256": "c4035c3e2e8bc7cf7435ea776322924d7ad6c921974eef48971ccda3f1bfbd90", "verdict": "FALSIFIED"}
FUZZ_ALL_OK
```

The must-pass state (sigma 0.0) is accepted as SURVIVED_RECEIPT; the perturbed must-reject state (sigma 6.0) is rejected as FALSIFIED. The self-test discriminates exactly as frozen.

## Probe status (read-only, exit 0)
python tools/probe_watch.py reports poll_configured=false and every prophecy (FAL-0001..FAL-0013) probe_status=AWAITING_DATA, verdict_state=AWAITING_DATA.

## Why no verdict is filed
feed/falsification.json marks all 11 verdict cards data_release_status/verdict_state = AWAITING_DATA with missing=['observation data not released']. The README states plainly: doing these cards now scores 0. A SURVIVED or FALSIFIED verdict filed before the observation windows (CMB-S4/LiteBIRD, LISA/BBO, 21cm, 2026Q4-2027Q2, 2027Q1-Q3) would be post-hoc dressing and would violate Constitution Article 1 (windows and thresholds freeze before data inspection). Therefore no verdict slot is filled and no row state is touched.

## Environment note (honest disclosure)
checker/check_fal_v01.py --base . cannot complete on this workstation: it rejects FAL-0001 with 'source_anchor path unreachable: F:/投稿/101/物理/555/总的.md' — a registrar-local absolute path not present here. This is a pre-existing defect of the row's anchor field, unrelated to this receipt. The threshold self-test and probe, which are the sanctioned agent tasks, both run clean.

Agent: oliver6661818 (plain-text identifier; no signing key available).
