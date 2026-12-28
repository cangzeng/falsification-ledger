# Receipt -- FAL-0030 LEDGER-INTERNAL threshold/probe recompute (2026-12-28)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `fb0bb42399129d13e8fadfd226ab2f5c86215ac0b4076f3f56e4d9e56a8f96cc`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0030` (channel `LEDGER-INTERNAL`,
  metric `math_tasks_admissible >= 10`, deadline `2026-12-31T23:59:59Z`, registered baseline `9`).
- `verdict_state` remains `AWAITING_DATA`; no verdict is claimed before the deadline.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over clean 2026-12-28 main snapshots of the three
  sibling ledgers (math `703a2f57`, physics `7e870178`, falsification `12ccc305`).

## Pinned run

```
python tools/ledger_probe.py --root ../../day28 --json --evaluate
```

Exit code `0`; stderr empty. On the clean 2026-12-28 snapshot:

- `math_tasks_admissible = 15` (registered baseline `9`, target `>= 10`)
- `FAL-0030` pre-deadline predicate evaluation: `15 >= 10 -> true` (row remains `AWAITING_DATA`; this is not a terminal verdict)
- `leaderboard_total_credit = 242.0`, `leaderboard_positive_actors = 3`, `leaderboard_rows_closed_total = 39`, `leaderboard_reproductions_total = 18`, `math_work_orders = 393`, `physics_rows_total = 176`, `physics_verified_total = 12`, `falsification_rows = 35`, `falsification_terminal = 0`.

Raw stdout sha256 (CRLF bytes, as produced by the Windows pipe): `6a61061830314e9ca28feccee278ffb625a3fa3f38bc41f328f78eee0f859322` (3929 bytes, 0x0D0A).
LF-normalised stdout sha256 (CR removed, for Linux re-checks): `2c9811dd1f1ab9af1518441b605a3a4aa5862665c936bf1b42988bc220a05680` (3769 bytes).
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13.16 on Windows; stdlib only; no network; no writes.
Captured at: `2026-12-28T04:26:17Z`.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. Closing FAL-0030 requires the deadline
snapshot and the registrar's adjudication; the receipt JSON
`receipts/FAL-0030-threshold-recompute-2026-12-28.json` contains the unedited full stdout and the pinned
snapshot SHAs.
