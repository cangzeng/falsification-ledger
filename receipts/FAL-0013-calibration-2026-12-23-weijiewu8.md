# FAL-0013 — Document the shared 5-sigma instrument calibration

30 exact boundary cases and 10 controls passed. The shared instrument was tested with synthetic inputs only. The row-specific script is pending. Runtime 3.12.16 differs from the declared 3.13.14, so this is a supplemental calibration record only. Leave the slot and AWAITING_DATA unchanged. No observational verdict.

## Reproduction

- [Source](https://github.com/cangzeng/falsification-ledger/blob/f9e76e6804ab7b4568007fd3f5db78d968e34d5a/tools/threshold_recompute.py)
- Original script SHA-256 `0f674246725c44c2aed72ef5dfce3a6ea6064765d55a98f21663663fda5c49b0`
- Repository command `python tools/threshold_recompute.py --self-test`
- Local equivalent used an isolated copy with CPython 3.12.16, `-IBS`, standard library only. Both runs exited 0 with identical stdout.
- Raw stdout SHA-256 (LF) `8ea4cfe2a3535bac6465f2503ac171c6852e5e2d8060482ea7b2b8da56533b81`

```text
PASS   boundary         observed=3/10 predicted=1/10 sigma=0.04 exact=FALSIFIED
PASS   boundary         observed=3/10 predicted=-3/10 sigma=0.12 exact=FALSIFIED
PASS   boundary         observed=2 predicted=0 sigma=0.4 exact=FALSIFIED
PASS   boundary         observed=12/5 predicted=23/10 sigma=0.02 exact=FALSIFIED
PASS   boundary         observed=-13/10 predicted=-17/10 sigma=0.08 exact=FALSIFIED
PASS   boundary         observed=109/10 predicted=101/10 sigma=0.16 exact=FALSIFIED
PASS   boundary         observed=-39/20 predicted=-16/5 sigma=0.25 exact=FALSIFIED
PASS   boundary         observed=16/5 predicted=7/10 sigma=0.5 exact=FALSIFIED
PASS   boundary         observed=13 predicted=11/2 sigma=1.5 exact=FALSIFIED
PASS   boundary         observed=159/10 predicted=9/10 sigma=3.0 exact=FALSIFIED
PASS   boundary         observed=11/20 predicted=1/10 sigma=0.09 exact=FALSIFIED
PASS   boundary         observed=1/4 predicted=-3/10 sigma=0.11 exact=FALSIFIED
PASS   boundary         observed=13/20 predicted=0 sigma=0.13 exact=FALSIFIED
PASS   boundary         observed=63/20 predicted=23/10 sigma=0.17 exact=FALSIFIED
PASS   boundary         observed=-13/20 predicted=-17/10 sigma=0.21 exact=FALSIFIED
PASS   boundary         observed=45/4 predicted=101/10 sigma=0.23 exact=FALSIFIED
PASS   boundary         observed=-37/20 predicted=-16/5 sigma=0.27 exact=FALSIFIED
PASS   boundary         observed=43/20 predicted=7/10 sigma=0.29 exact=FALSIFIED
PASS   boundary         observed=141/20 predicted=11/2 sigma=0.31 exact=FALSIFIED
PASS   boundary         observed=51/20 predicted=9/10 sigma=0.33 exact=FALSIFIED
PASS   boundary         observed=39/20 predicted=1/10 sigma=0.37 exact=FALSIFIED
PASS   boundary         observed=33/20 predicted=-3/10 sigma=0.39 exact=FALSIFIED
PASS   boundary         observed=41/20 predicted=0 sigma=0.41 exact=FALSIFIED
PASS   boundary         observed=89/20 predicted=23/10 sigma=0.43 exact=FALSIFIED
PASS   boundary         observed=13/20 predicted=-17/10 sigma=0.47 exact=FALSIFIED
PASS   boundary         observed=251/20 predicted=101/10 sigma=0.49 exact=FALSIFIED
PASS   boundary         observed=-13/20 predicted=-16/5 sigma=0.51 exact=FALSIFIED
PASS   boundary         observed=37/10 predicted=7/10 sigma=0.6 exact=FALSIFIED
PASS   boundary         observed=9 predicted=11/2 sigma=0.7 exact=FALSIFIED
PASS   boundary         observed=27/5 predicted=9/10 sigma=0.9 exact=FALSIFIED
PASS   control-inside   observed=37/125 predicted=0.1 sigma=0.04 exact=SURVIVED_RECEIPT
PASS   control-outside  observed=38/125 predicted=0.1 sigma=0.04 exact=FALSIFIED
PASS   control-inside   observed=86/125 predicted=0.1 sigma=0.12 exact=SURVIVED_RECEIPT
PASS   control-outside  observed=89/125 predicted=0.1 sigma=0.12 exact=FALSIFIED
PASS   control-inside   observed=103/50 predicted=0.1 sigma=0.4 exact=SURVIVED_RECEIPT
PASS   control-outside  observed=107/50 predicted=0.1 sigma=0.4 exact=FALSIFIED
PASS   control-inside   observed=99/10 predicted=0.1 sigma=2.0 exact=SURVIVED_RECEIPT
PASS   control-outside  observed=103/10 predicted=0.1 sigma=2.0 exact=FALSIFIED
PASS   control-inside   observed=123/5 predicted=0.1 sigma=5.0 exact=SURVIVED_RECEIPT
PASS   control-outside  observed=128/5 predicted=0.1 sigma=5.0 exact=FALSIFIED
SELFTEST cases=40 boundary=30 controls=10 mismatched=0
FUZZ_ALL_OK
```
