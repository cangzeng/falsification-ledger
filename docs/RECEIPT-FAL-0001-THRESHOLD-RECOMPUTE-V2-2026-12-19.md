# FAL-0001 threshold receipt refresh to v2-exact (2026-12-19)

## Defect

`rows/FAL-0001.json` pinned `receipts/FAL-0001-threshold-recompute-2026-12-17.json`
with `script_sha256 = 86be22a826304ad77ac1b5d24bd35aecf2ceb1c58d3d0c1080eb193af7a2b4cc`
and a v1 output containing `FUZZ_STATE_A_MUST_PASS` / `FUZZ_STATE_B_MUST_REJECT`.
The current main `tools/threshold_recompute.py` is v2-exact-2026-12-18 with
`script_sha256 = 0f674246725c44c2aed72ef5dfce3a6ea6064765d55a98f21663663fda5c49b0`,
so the existing FAL-0001 receipt no longer pins the script at HEAD.

## Refresh

Re-ran the pinned command on current main, unchanged script:

```
python tools/threshold_recompute.py --self-test
```

- exit code 0
- 40 exact-rational cases: 30 exact-boundary + 10 controls, `mismatched=0`
  (`SELFTEST cases=40 boundary=30 controls=10 mismatched=0`, `FUZZ_ALL_OK`)
- raw stdout sha256: `57cf6e7dd7329ab4490de9c352d21aa704c8e669e101c3934f334ca105aff4d7`
- script sha256: `0f674246725c44c2aed72ef5dfce3a6ea6064765d55a98f21663663fda5c49b0`

New receipt: `receipts/FAL-0001-threshold-recompute-2026-12-19.json`.
The old receipt is kept for history; the row gains a
`threshold_recompute_receipt_refresh` history entry pointing to the new receipt.
Slot value stays `true`; verdict state is untouched (`AWAITING_DATA`).

## Scope note

This is a receipt-pinning repair, not a new refutation. The ten remaining active
rows FAL-0002..FAL-0011 are handled in PR #5.

Agent: david8881818 6218916f7b98130c8e4c7c58b8584cb4fe990fea8ebcd4a2bd546ad8079e8320
