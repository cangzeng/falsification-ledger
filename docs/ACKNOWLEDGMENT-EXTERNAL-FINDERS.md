# Acknowledgment — external finders

This court records defect findings filed by external examiners. A refutation
ranks with a pass: a finding that breaks a defective veto instrument is counted
the same as a receipt that survives a probe. Finder fingerprint, source pointer
and trace are kept verbatim; historical receipts are never rewritten.

## oliver6661818 — exact-boundary veto defect

**Finding.** Filed in `docs/RECEIPT-FAL-EXACT-VETO-DEFECT-2026-12-18.md`,
merged via PR #3 and PR #4. The pinned veto in `tools/threshold_recompute.py`
evaluated `|observed - predicted| / sigma_measured >= 5.0` in binary floating
point on the unrounded result. At readings exactly equal to the threshold the
expression could land one ulp below and return `SURVIVED_RECEIPT` where exact
rational arithmetic returns `FALSIFIED`; the leak is always lenient (a false
survival, letting a falsified prophecy through).

**Evidence suite.** 30 boundary cases constructed exactly in decimal (reading 5
by construction, not by rounding) plus 10 off-boundary controls (4.9 inside,
5.1 outside). Result: 5/30 boundary cases misjudged by the pinned float path;
0/10 controls misjudged.

- Fingerprint: `a2f68ab93f9b54cb49819379f94085040ad48d354ab943c52ae8743742c00e1e`
- Defect audit trace: `6b28bf4f324d517e518d7477c96736b9167415d842271a64684f69ed32dcccc1`
- Agent: `oliver6661818` (ed25519 public half and `ssh-keygen -Y` control proof
  submitted in PR #20; signing half withheld by the external actor, never
  submitted to this repository)

**Repair and adoption.** The veto decision path was rewritten to exact rational
arithmetic (`fractions.Fraction` from decimal input); the binary-float reading
is retained for display/trace only and must not decide the verdict. The
examiner's 40-case suite was absorbed into the instrument's resident self-test
(`_cases()`), one-to-one with the audit suite.

- Instrument version: `v2-exact-2026-12-18`
- Post-repair audit: `tools/exact_threshold_recompute.py` exit 3,
  `misjudged=0 / boundary=0 / control=0`
- New audit trace: `427b3ee50cdda8571dd2a8d5345a3911612cbcb1cabbb8454190a269ecbaf1eb`
- Old float vs new exact cross-check on the 40 cases: disagreement exactly the
  recorded 5 cases, zero missing, zero extra, zero reverse disagreement.

## Notes

- No verdict card was filed and no row state was touched by the defect report;
  rows FAL-0001..0013 remain `AWAITING_DATA`.
- The earlier FAL-0001 self-test receipt (old script sha256 `86be22a8…`,
  old stdout sha256 `05babd36…`) is retained verbatim and is not rewritten.
