# Receipt — FAL-0027 LEDGER-INTERNAL threshold/probe recompute (2026-12-23)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `9dc5baf985a6873d21eda406fb25cbb1a0e8b34f4666e2d99a778144b8b1cf33`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0027` (channel `LEDGER-INTERNAL`, metric `leaderboard_positive_actors >= 3`, deadline `2026-12-31T23:59:59Z`).
- `verdict_state` remains `AWAITING_DATA`; no verdict is claimed before the deadline.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over clean 2026-12-23 codeload main snapshots of the three sibling ledgers.

## Pinned run

```
python tools/ledger_probe.py --root ../../probe_root23 --json --evaluate
```

Exit code `0`; stderr empty. The evaluator emitted metrics and all 20 registered verdicts in this snapshot. On the clean 2026-12-23 snapshot:

- `leaderboard_positive_actors = 3` (registered baseline `2`, target `>= 3`)
- `FAL-0027` pre-deadline predicate evaluation: `3 >= 3 -> true` (row remains `AWAITING_DATA`; this is not a terminal verdict)
- `leaderboard_total_credit = 222.0`, `leaderboard_rows_closed_total = 25`, `math_work_orders = 302`, `physics_rows_total = 126`, `falsification_rows = 35`, `falsification_terminal = 0`.

Raw stdout sha256 (LF-normalized): `90e342cd24fa8d7a6479e3584e8aedbe0cd228dc1d731a03864dce6afa052118`.
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13 on Windows; stdlib only; no network; no writes.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. Closing FAL-0027 requires the deadline snapshot and the registrar's adjudication; the receipt JSON `receipts/FAL-0027-threshold-recompute-2026-12-23.json` contains the unedited full stdout and the pinned snapshot SHAs.
