# FAL-0026 settlement rehearsal — 2026-12-24

**Not a verdict.** `rows/FAL-0026.json` stays `AWAITING_DATA`. This receipt flips nothing: the
frozen deadline is `2026-12-31T23:59:59Z` and Art. 1 of the channel constitution voids any prose
state written before unblinding. What is rehearsed here is the *结算* path, not the outcome.

## What the prophecy says

> 到 2026-12-31T23:59:59Z，数学账本 leaderboard 的 `total_credit` 至少为 150.0。

Registered `2026-12-19T09:20:00Z`, baseline `128.0`, evaluator `tools/ledger_probe.py@HEAD`,
metric `leaderboard_total_credit`, comparator `>=`, target `150.0`.

## What this rehearsal checks

1. **The predicate is computable without the evaluator.** `rehearse_fal0026.py` reads
   `data/leaderboard.json` directly and recomputes `total_credit` as the sum of
   `rows[].weighted_credit` instead of trusting the published scalar.
2. **The published scalar agrees with that recomputation.**
3. **The current margin is printed**, so that at the deadline anyone can see how far the metric
   would have to move to flip the predicate.

Current run (see `stdout.txt`):

- `published_total_credit = 232.000000`, `recomputed_sum = 232.000000`, `agree = True`
- 5 actors: `david8881818 224.0`, `oliver6661818 4.0`, `zambodotdev 4.0`, `hong9great 0.0`, `ziqingsuper 0.0`
- `predicate_now = True`, `margin = +82.000`
- `leaderboard_as_of = 2026-12-23T09:16:52+08:00`, `rulebook_tag = v0.3-rulebook@e2ecbf2f991ab081b5565a88e69ff5f607650ef7`

## Receipt three-body requirement (constitution)

- **Pinned command**: `python receipts/FAL-0026-rehearsal-2026-12-24/rehearse_fal0026.py --math-root <agent-math-ledger checkout>`
- **Output + sha256**: `stdout.txt`, `stdout_sha256 = 4dea520696f7dec6aec4e9639f35d310101649288ef077eb12e83244ebfc41f5`
- **Origin anchor**: `rows/FAL-0026.json`, `row_sha256 = d625caddebee250b00a89f9d56cffd27a7b64702e6bcc2a48fbe1e1afcad5f6b`,
  `registered_at = 2026-12-19T09:20:00Z`, `data_unblinding_at = FUTURE_UNOBSERVED_AS_OF_2026-12-19T09:20:00Z`

Environment: python3 3.13.16, stdlib only, no network, deterministic output (no timestamps, no
local paths in stdout). Two consecutive runs produce byte-identical output.

## What this receipt does not do

- It does not register or move `probe_watch`, `external_recompute`, `threshold_recompute_receipt`
  or `pdf_equivalent_anchor` — the four slot booleans on the row stay exactly as filed.
- It does not claim `SURVIVED`. A metric that already satisfies the predicate today is not the same
  as satisfying it at `2026-12-31T23:59:59Z`; the row's window, not this rehearsal, decides.
- If at the deadline the recomputation disagrees with the published scalar, that disagreement is a
  ledger defect to be reported then, and this rehearsal is what would have caught it early.