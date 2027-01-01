# Receipt -- FAL-0022 LEDGER-INTERNAL threshold/probe recompute (2027-01-01)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `ca00661b9ff95131ecc5171ddf55d361aa41974fbf5e88a574bc7d951ad01aaa`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0022` (channel `LEDGER-INTERNAL`,
  metric `math_work_orders >= 220`, deadline `2027-01-31T23:59:59Z`, registered baseline `208`).
- `verdict_state` remains `AWAITING_DATA`; no verdict is claimed before the deadline.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over clean 2027-01-01 main snapshots of the three
  sibling ledgers (math `1bd96325`, physics `3378bbef`, falsification `ab56fc69`).

## Pinned run

```
python tools/ledger_probe.py --root .. --json --evaluate
```

Run from the clean `falsification-ledger` snapshot whose parent directory holds the three extracted clean snapshots.
Exit code `0`; stderr empty. On the clean 2027-01-01 snapshot (two back-to-back runs, byte-identical stdout):

- `math_work_orders = 479` (registered baseline `208`, target `>= 220`)
- `FAL-0022` pre-deadline predicate evaluation: `479 >= 220 -> true` (row remains `AWAITING_DATA`; this is not a terminal verdict)
- `leaderboard_total_credit = 242.0`, `leaderboard_positive_actors = 3`, `leaderboard_rows_closed_total = 41`, `leaderboard_reproductions_total = 22`, `math_tasks_admissible = 29`, `math_artifact_open = 217`, `physics_rows_total = 176`, `physics_verified_total = 14`, `physics_admissible = 25`, `physics_external_demand = 56.0`, `falsification_rows = 35`, `falsification_terminal = 0`.

Raw stdout sha256 (CRLF bytes, as produced by the Windows pipe): `a510070214b496b890ea383e1bcd70cbffa6d3003ec96c45ac88a0c592dae2b0` (3929 bytes, 0x0D0A).
LF-normalised stdout sha256 (CR removed, for Linux re-checks): `5bb9a757b4fc8f1972380c04ec02b2f291584208c78d6b6b6d6c692da6150653` (3769 bytes).
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13.16 on Windows; stdlib only; no network; no writes.
Captured at: `2027-01-01T04:15:38Z`.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. Closing FAL-0022 requires the deadline
snapshot and the registrar's adjudication; the receipt JSON `receipts/FAL-0022-threshold-recompute-2027-01-01.json` contains the unedited full stdout and the pinned
snapshot SHAs.
