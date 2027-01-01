# Receipt -- FAL-0028 LEDGER-INTERNAL threshold/probe recompute (2026-12-31)

External slot completion by GitHub account `david8881818` (ed25519 fingerprint `499039d265a68891aafb3e05ee09bd423465d5d71620f13f95a021cb6658607e`).

## Scope

- Fills `protocol_slots.threshold_recompute_receipt: false -> true` on `FAL-0028` (channel `LEDGER-INTERNAL`,
  metric `leaderboard_rows_closed_total >= 20`, deadline `2026-12-31T23:59:59Z`, registered baseline `15`).
- `verdict_state` remains `AWAITING_DATA`; no verdict is claimed before the deadline.
- The pinned probe is `tools/ledger_probe.py@HEAD`, evaluated over clean 2026-12-31 main snapshots of the three
  sibling ledgers (math `20dbafa9`, physics `3378bbef`, falsification `ab56fc69`).

## Pinned run

```
python tools/ledger_probe.py --root ../../day28 --json --evaluate
```

Exit code `0`; stderr empty. On the clean 2026-12-31 snapshot (two back-to-back runs, byte-identical stdout):

- `leaderboard_rows_closed_total = 41` (registered baseline `15`, target `>= 20`)
- `FAL-0028` pre-deadline predicate evaluation: `41 >= 20 -> true` (row remains `AWAITING_DATA`; this is not a terminal verdict)
- `leaderboard_total_credit = 242.0`, `leaderboard_positive_actors = 3`, `leaderboard_reproductions_total = 21`, `math_tasks_admissible = 16`, `math_work_orders = 432`, `physics_rows_total = 176`, `physics_verified_total = 14`, `falsification_rows = 35`, `falsification_terminal = 0`.

Raw stdout sha256 (CRLF bytes, as produced by the Windows pipe): `d689754ba104ad2713c3fbf4347f3a185e8683cc8695ee681e7986600b59c26c` (3929 bytes, 0x0D0A).
LF-normalised stdout sha256 (CR removed, for Linux re-checks): `5e6771e6c140eaa644b1152f4d68531eafcabb552eee749c2a578a6268b13893` (3769 bytes).
`tools/ledger_probe.py` sha256: `64fc4936f800c6874b757588f13a98adb6e2206d65ae00e479f6ceeb3c039c9f`.
Environment: Python 3.13.16 on Windows; stdlib only; no network; no writes.
Captured at: `2026-12-31T02:27:01Z`.

## Non-verdict note

This is a receipt for the threshold-recompute slot, not a verdict. Closing FAL-0028 requires the deadline
snapshot and the registrar's adjudication; the receipt JSON
`receipts/FAL-0028-threshold-recompute-2026-12-31.json` contains the unedited full stdout and the pinned
snapshot SHAs.
