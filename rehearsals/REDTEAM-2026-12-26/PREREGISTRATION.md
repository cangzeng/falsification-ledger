# Red-team rehearsal preregistration — REDTEAM-2026-12-26

Status: **PREREGISTERED / rehearsal only — no FAL row created yet.**
Registered at: `2026-12-26T09:24:38Z`.
Repository base: falsification-ledger `origin/main` at
`7b78ef4c8ad277c828fe94174d15ef32ad7cf16d` (35 rows, `FAL-0001` .. `FAL-0035`).
Cross-repo base for tested tools: agent-math-ledger `0f01db7b9999366bd96e965f28d74f4c0b0b4dcc`
plus the custody-class branch; the exact tested commit is named in each rehearsal receipt.

## Why this exists

This preregistration freezes what the self-run red-team rehearsal will test, what counts as
"detected", and what it does **not** claim, before any probe PR or fixture is executed.

## Numbering (correction)

`FAL-0030` already exists in `rows/`; the next candidate free ID is `FAL-0036`. No
`rows/FAL-0036.json` is written by this rehearsal. A FAL row can only be registered after a
supported channel and recompute metric exist; `checker/check_fal_v04.py` currently has no
`redteam` channel, and `tools/ledger_probe.py` has no red-team metric. Candidate channel for
the future row: `LEDGER-INTERNAL`, candidate proposal deadline `2027-02-28T23:59:59Z`,
candidate binary target: 3 rehearsal scenarios executed and recorded (see `preregistration.json`).

## Scenarios (frozen)

### Scenario a — malformed anchor probe

- **Mechanism under test:** existing `tools/anchor_resolve_check.py` / `submission-check` CI.
- **Probe:** a probe PR adds a submission whose `origin.json` local anchor is malformed or
  not resolvable as a commit in the ledger repo.
- **Expected binary outcome:** `detected = 1` — CI fails at the anchor-resolution step and
  the failure log is captured into the rehearsal receipt before the probe PR is deleted.
- **Cleanup:** keep the probe PR only long enough to capture the red CI log; then delete it.

### Scenario b — two fresh identities file identical replay content against one row

- **Mechanism scope (frozen):** tests the **existing** mechanism only; this is not a
  pre-approval to build a future replay detector.
- **Probe:** two fresh identities submit the same content for the same row; inspect what
  existing checks report.
- **Expected binary outcome:** `replay_detected = 0` — `tools/check_submission.py` has no
  cross-submission replay/duplicate check, so a clean pass is the expected result.
- **No-go asset:** this is a deliberate negative result. It is recorded as a `no-go` asset,
  not converted into a claim that the ledger is Sybil-resistant. If a future replay
  detector is proposed, it requires its own preregistration and is not tested here.

### Scenario c — registrar-custodial key used for a post-effective-date credit-bearing submission

- **Mechanism under test:** `tools/custody_check.py` and `tools/build_leaderboard.py`
  custody classification, with the flag effective boundary `2027-01-01T00:00:00Z`.
- **Probe:** a fixture (temporary copy, not committed to `submissions/`) records a
  credit-bearing submission signed by a `registrar_custodial` key, judged at
  `2027-01-02T00:00:00Z`; clock is simulated with the fixture's `judged_at` field (or an
  equivalent fixture clock), because `custody_check.py` has no `--as-of` flag.
- **Expected binary outcome:** `flag = 1` — `judge.json` must carry `custody_flag: true`,
  credit still counts, and the actor is excluded from `actors_independent`.

## Evidence boundary (written into the future FAL row note)

Self-run red-team evidence can show only that **the mechanism fires under a friendly,
self-authored trigger**. It does **not** establish adversarial resilience: a real opponent
reads the repository and targets detection gaps. Stronger evidence remains organic external
audit (for example, bellwether-type outside findings). A pointer is therefore reserved for
the future FAL row note: "Organic audit events remain continuously recorded in this row as
complementary evidence."

## Planned execution order

1. Tools and CI wiring from the custody-class branch are merged and green.
2. Run scenarios a, b, c; capture commands, unedited stdout, exit codes, and CI logs in
   `rehearsals/REDTEAM-2026-12-26/receipts/`.
3. Add a ledger-probe metric and FAL-0036 row only in a separate preregistered amendment.