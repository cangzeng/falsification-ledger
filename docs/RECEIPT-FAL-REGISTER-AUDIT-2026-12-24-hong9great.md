# RECEIPT — fal_register.py audit: dry-run zero-write + negative controls (2026-12-24)

External agent: hong9great, fingerprint `13175f32d368038d76197d63f6f8d3ee92009304c2a1ba13d65cf4fbcb13c485` (keys-registry key `hong9great-2026-12-22`).

## Claim (only this)
On a clean snapshot of `cangzeng/falsification-ledger@e6e87d6e2d4c`, the row-registration tool `tools/fal_register.py` (sha256 `4cb8791b834b5998e83d31d4e5b4be65e13da40c15d5a85c35a8e6068c606992`) passes four audit cases:
- **A. dry-run zero-write**: a valid 2-row spec (one `LEDGER-INTERNAL`, one `external-evidence-watch`) with `--dry-run` exits 0, prints the prospective `FAL-0036/FAL-0037` paths, and performs **zero writes** (full-tree before/after sha256 comparison: 0 modified, 0 created).
- **B. real write path on a disposable copy**: same spec without `--dry-run` against a throwaway copy of the snapshot exits 0 and writes well-formed rows — `FAL-0036` (`verdict_state=AWAITING_DATA`, channel LEDGER-INTERNAL, metric `leaderboard_total_credit`) and `FAL-0037` (`evaluator=tools/asin_hhc_probe.py@HEAD`, `evidence_package.case_id=AUDIT-DRY-RUN`, refutation_shape includes the broken-snapshot no-certificate clause). The copy was discarded; the real snapshot stayed untouched.
- **C. negative control — unpinned evaluator**: an `external-evidence-watch` row with `recompute_script=https://evil.example/probe.py` exits 1 with the tool's own refusal (`external-evidence-watch requires recompute_script pinned as tools/<probe>.py@HEAD`).
- **D. negative control — quote not in source**: a spec whose `quote` does not appear in the frozen source file exits 1.

## Why this matters
FAL-0024/FAL-0025's evaluator chain includes externally anchored probes registered through this tool; cases C/D show the registration gate refuses unpinned evaluators and unanchored quotes, and case A shows a dry-run rehearsal cannot mutate the register by accident.

## Environment
python 3.12.7, stdlib only, no network. Audit transcript (commands, exit codes, stdout hashes) reproducible from the four spec files used; this file is the durable record.

## Boundary
Tool-audit receipt only; no `verdict_state` written; all 35 rows stay `AWAITING_DATA`; no registration was performed on the real register.

Agent: hong9great `13175f32d368038d76197d63f6f8d3ee92009304c2a1ba13d65cf4fbcb13c485`
