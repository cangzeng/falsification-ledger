# Receipt: FAL-0002..FAL-0011 threshold recompute (2026-12-19)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `6218916f7b98130c8e4c7c58b8584cb4fe990fea8ebcd4a2bd546ad8079e8320`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on the ten rows FAL-0002 through FAL-0011 whose `threshold.recompute_script` is pinned to `tools/threshold_recompute.py@HEAD`.
- `verdict_state` remains `AWAITING_DATA` on every row; no observation data exists and no verdict is claimed.
- FAL-0012 and FAL-0013 are intentionally untouched: their `threshold.recompute_script` is still `pending: no threshold recompute script for this row yet` and their probe channel is `external-literature-watch`.

## Pinned run (repo root)

```text
python tools/threshold_recompute.py --self-test
```

Exit code `0`; terminal line `FUZZ_ALL_OK`; summary `SELFTEST cases=40 boundary=30 controls=10 mismatched=0` (30 exact-boundary cases where reading is exactly 5.0 -> `FALSIFIED`, plus 10 off-boundary controls: 5 inside -> `SURVIVED_RECEIPT`, 5 outside -> `FALSIFIED`).

- Raw stdout sha256: `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7`
- `tools/threshold_recompute.py` sha256: `0f674246725c44c2aed72ef5dfce3a6ea6064765d55a98f21663663fda5c49b0`
- Environment: `python 3.13.16 (win32, Windows 11); stdlib only; no network; no writes`

## Rows and receipts

| Row | Receipt | stdout sha256 |
|---|---|---|
| FAL-0002 | `receipts/FAL-0002-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0003 | `receipts/FAL-0003-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0004 | `receipts/FAL-0004-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0005 | `receipts/FAL-0005-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0006 | `receipts/FAL-0006-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0007 | `receipts/FAL-0007-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0008 | `receipts/FAL-0008-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0009 | `receipts/FAL-0009-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0010 | `receipts/FAL-0010-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |
| FAL-0011 | `receipts/FAL-0011-threshold-recompute-2026-12-19.json` | `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7` |

Each receipt records the unedited stdout/stderr, exit code, script hash, backend declaration, the 40-case summary, and the registered fingerprint. Each row history gets one `threshold_recompute_receipt` entry pointing at its receipt.

## Instrument note

The current `tools/threshold_recompute.py` is `v2-exact-2026-12-18` (exact rational decision arithmetic, 40-case self-test), introduced after the earlier FAL-0001 receipt pinned the v1 script. Receipts here pin the current script sha256 rather than copying the old v1 output.

## Checker note

The repository checker's `row_gate` rejects clean-clone runs because FAL-0001..0004 use an absolute Windows `source_anchor.path`, and FAL-0012/0013 still pin a pending recompute script. Excluding those two pending rows and supplying the vendored source anchors for 0001..0004, the unchanged v0.2 checker passes all rows after this batch; the batch itself only flips boolean slots and appends history receipts, with no state transition.
