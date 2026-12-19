# CHECKER v0.4 diff — 2026-12-19

`checker/check_fal_v04.py` adds the `external-evidence-watch` channel on top of
v0.3; existing channels and rules are unchanged.

1. **Channel**: `external-evidence-watch` for evidence-pack assertions whose
   source is a frozen external package and whose deciding observation is a
   public snapshot at a future deadline.
2. **Pinned observer**: `threshold.recompute_script` must be
   `tools/<probe>.py@HEAD`; `probe` must declare `metric`, `comparator`,
   `target`, and `evidence_package` provenance.
3. **Selection file**: docs gate also requires
   `docs/SELECTION-FAL-EXTERNAL-EVIDENCE-2026-12-19.md` frozen at
   `2026-12-19T08:00:00Z` with E1–E4; rows registered before that date are
   rejected.
4. **Poison case** unchanged: PREREGISTERED wearing POST_HOC sentinel rejected.
5. First rows: `FAL-0024` (`asin_hhc_footprint_count == 0`, deadline
   `2026-12-31T23:59:59Z`) and liveness control `FAL-0025`
   (`asin_hhc_head_seq >= 832`), observer `tools/asin_hhc_probe.py@HEAD`.