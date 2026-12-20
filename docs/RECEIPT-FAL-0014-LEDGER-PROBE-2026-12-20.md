# Receipt — FAL-0014 LEDGER-INTERNAL threshold/probe recompute (2026-12-20)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `6218916f7b98130c8e4c7c58b8584cb4fe990fea8ebcd4a2bd546ad8079e8320`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0014` (`ip-14`, channel `LEDGER-INTERNAL`, metric `new_physics_verified >= 1`, deadline `2027-01-31T23:59:59Z`).
- `verdict_state` remains `AWAITING_DATA`; no observation data exists and no verdict is claimed.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over a clean snapshot root containing the three sibling ledgers.

## Pinned run

```
python tools/ledger_probe.py --root ../probe_root --json --evaluate
```

Exit code `0`; stderr empty. The evaluator emitted metrics and all 22 registered `LEDGER-INTERNAL` verdicts. On the clean 2026-12-20 snapshot:

- `new_physics_verified = 0` (matches `probe.registered_baseline = 0`)
- `FAL-0014` current predicate: `0 >= 1 -> false` (before the deadline; row remains `AWAITING_DATA`)
- `physics_external_demand = 12.0`, `physics_admissible = 29`, `falsification_rows = 35`, `math_work_orders = 296` on the same snapshot.

Raw stdout sha256: `12aed2e73d7e987035b92fbca991e2819bf12d9e0cb9f839b7c21c4fd1f87eff`.
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13.16 on Windows; stdlib only; no network; no writes to the sibling repos.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. The binary predicate is explicitly evaluated as false at baseline; closing the row requires the deadline snapshot and the registrar's adjudication. The receipt JSON is `receipts/FAL-0014-threshold-recompute-2026-12-20.json`, containing the unedited full stdout.
