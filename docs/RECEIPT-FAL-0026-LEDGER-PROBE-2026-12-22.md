# Receipt — FAL-0026 LEDGER-INTERNAL threshold/probe recompute (2026-12-22)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `6218916f7b98130c8e4c7c58b8584cb4fe990fea8ebcd4a2bd546ad8079e8320`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0026` (channel `LEDGER-INTERNAL`, metric `leaderboard_total_credit >= 150.0`, deadline `2026-12-31T23:59:59Z`).
- `verdict_state` remains `AWAITING_DATA`; no verdict is claimed before the deadline.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over clean 2026-12-22 codeload main snapshots of the three sibling ledgers.

## Pinned run

```
python tools/ledger_probe.py --root ../../probe_root22 --json --evaluate
```

Exit code `0`; stderr empty. The evaluator emitted metrics and all 20 registered verdicts in this snapshot. On the clean 2026-12-22 snapshot:

- `leaderboard_total_credit = 212.0` (registered baseline `128.0`, target `>= 150.0`)
- `FAL-0026` pre-deadline predicate evaluation: `212.0 >= 150.0 -> true` (row remains `AWAITING_DATA`; this is not a terminal verdict)
- `leaderboard_positive_actors = 3`, `leaderboard_rows_closed_total = 24`, `math_work_orders = 302`, `physics_rows_total = 126`, `falsification_rows = 35`, `falsification_terminal = 0`.

Raw stdout sha256 (LF-normalized): `c85aff3e6b25150b3ea2ad78f91439fef34cfafaabbdb1c40a6bf052e01eacc9`.
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13 on Windows; stdlib only; no network; no writes.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. Closing FAL-0026 requires the deadline snapshot and the registrar's adjudication; the receipt JSON `receipts/FAL-0026-threshold-recompute-2026-12-22.json` contains the unedited full stdout and the pinned snapshot SHAs.
