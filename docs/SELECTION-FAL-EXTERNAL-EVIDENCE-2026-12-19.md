# Selection standard: external evidence-pack assertions (2026-12-19)

Freeze: `2026-12-19T08:00:00Z` (criteria fixed before the first row of this channel).

This channel standardises the manual evidence-pack observation pattern
(judgment-factory case ASIN-HHC-QUEST-004-2026-12-13) into a standard FAL row.
It borrows the pre-registration discipline of the existing court without
pretending the external ledger is machine-decidable inside the registrar's
sealed environment.

## Criteria

- **E1 — frozen provenance**: the assertion must descend from a frozen evidence
  package with a commit/manifest and a public read-only endpoint; the exact
  assertion clause is quoted in a frozen local source file with its sha256.
- **E2 — pinned observer with self-check**: the metric is computed by a repo
  script pinned as `tools/<probe>.py@HEAD`; the probe must verify the snapshot
  before emitting any number (seq continuity, prev_hash linkage, modern canon
  hashes, head == last entry when present). An invalid snapshot yields no
  metric and no certificate.
- **E3 — forward window only**: the row is registered after the baseline
  snapshot but strictly before its deadline and before the deciding snapshot;
  baseline, deadline and metric are frozen at registration. Post-hoc rewrites
  are REVERSAL, not silently re-dated rows.
- **E4 — falsifier and liveness**: the row states what snapshot value falsifies
  it and what counts as a survival receipt (never proof of the external
  claim). Where absence is the claim (`footprint == 0`), a separate liveness
  control row records the expected head progress so a stalled ledger cannot
  masquerade as survival.