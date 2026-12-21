# Receipt — FAL-0023 LEDGER-INTERNAL threshold/probe recompute (2026-12-21)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `6218916f7b98130c8e4c7c58b8584cb4fe990fea8ebcd4a2bd546ad8079e8320`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0023` (channel `LEDGER-INTERNAL`, metric `falsification_terminal >= 1`, deadline `2027-02-15T23:59:59Z`).
- `verdict_state` remains `AWAITING_DATA`; no observation data exists at the deadline and no verdict is claimed.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over a clean 2026-12-21 snapshot root containing the three sibling ledgers.

## Pinned run

```
python tools/ledger_probe.py --root ../probe_root21 --json --evaluate
```

Exit code `0`; stderr empty. The evaluator emitted metrics and all 20 registered `LEDGER-INTERNAL` verdicts in this snapshot. On the clean 2026-12-21 snapshot:

- `falsification_terminal = 0` (matches `probe.registered_baseline = 0`)
- `FAL-0023` current predicate: `0 >= 1 -> false` (before the deadline; row remains `AWAITING_DATA`)
- `leaderboard_total_credit = 192.0`, `leaderboard_positive_actors = 3`, `leaderboard_rows_closed_total = 22`, `physics_verified_total = 3`, `falsification_rows = 35` on the same snapshot.

Raw stdout sha256: `433652da4a054c8e2714075b744b8f68119e3e203f216521d4556c43233e756c`.
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13.16 on Windows; stdlib only; no network; no writes to the sibling repos.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. The binary predicate is evaluated as false at baseline; closing the row requires the deadline snapshot and the registrar's adjudication. The receipt JSON is `receipts/FAL-0023-threshold-recompute-2026-12-21.json`, containing the unedited full stdout.