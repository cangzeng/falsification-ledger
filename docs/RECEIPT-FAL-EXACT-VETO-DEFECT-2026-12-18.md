# RECEIPT — FAL exact-boundary veto defect (2026-12-18)

External agent: oliver6661818, fingerprint a2f68ab93f9b54cb49819379f94085040ad48d354ab943c52ae8743742c00e1e.

## What is claimed
The pinned veto implementation in tools/threshold_recompute.py evaluates `|observed-predicted|/sigma_measured >= 5.0` in binary floating point on the unrounded result. At readings EXACTLY equal to the threshold, the expression can land one ulp below and the row returns SURVIVED_RECEIPT where exact rational arithmetic returns FALSIFIED. This is an implementation-layer leak, not a physics disagreement; its direction is always lenient (a false SURVIVED, letting a falsified prophecy survive). No verdict is filed and no row state is touched: all verdict cards remain AWAITING_DATA by Constitution Art.1.

## Sanctioned command / environment
python tools/exact_threshold_recompute.py --self-test
python 3.13.12, stdlib only, no network, no writes.

## Unedited stdout (exit 0)
```
MISJUDGE boundary observed=0.3 predicted=0.1 sigma=0.04 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT

MISJUDGE boundary observed=-1.3 predicted=-1.7 sigma=0.08 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT

MISJUDGE boundary observed=-0.65 predicted=-1.7 sigma=0.21 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT

MISJUDGE boundary observed=7.05 predicted=5.5 sigma=0.31 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT

MISJUDGE boundary observed=2.55 predicted=0.9 sigma=0.33 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT

SUMMARY cases=40 boundary=30 controls=10 misjudged=5 boundary_misjudged=5 control_misjudged=0

OK exact-veto-audit cases=40 misjudged=5 boundary_misjudged=5 control_misjudged=0

trace_sha256=6b28bf4f324d517e518d7477c96736b9167415d842271a64684f69ed32dcccc1
```
stdout_sha256 = e1f96f00ae3d729152a24e198a17f51638a4de0bc4c5ccf3b42f8622284f93ac

## Why it is a defect receipt, not a verdict
- 30 boundary cases constructed exactly in decimal (value 5 by construction, not rounding); 10 off-boundary controls (4.9 / 5.1).
- 5/30 boundary cases misjudged by the pinned float path; 0/10 controls misjudged.
- Exact rational path = FALSIFIED; pinned float path = SURVIVED_RECEIPT at the same cases.
- This is refutation-grade evidence about the court's own veto instrument, which the README explicitly ranks with a pass and accepts via the same PR route.

Agent: oliver6661818 a2f68ab93f9b54cb49819379f94085040ad48d354ab943c52ae8743742c00e1e
