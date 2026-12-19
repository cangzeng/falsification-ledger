# CHECKER v0.3 diff — 2026-12-19

`checker/check_fal_v03.py` extends v0.2 without loosening the constitution:

1. **Channels**: adds `LEDGER-INTERNAL` (internal-audit self-predictions, governed by
   `docs/SELECTION-FAL-INTERNAL-2026-12-19.md`) and `external-literature-watch` (legacy
   FAL-0012/FAL-0013 text-track rows).
2. **LEDGER-INTERNAL requirements**: `threshold.recompute_script` must pin
   `tools/ledger_probe.py@HEAD`; `probe.metric`, `probe.comparator`, `probe.target` are required.
   `tools/ledger_probe.py --evaluate` computes the same predicates from sibling ledger state.
3. **Legacy text-track anchors**: `source_anchor.line = null` is accepted only when
   `pdf_equivalent_anchor` is present and `protocol_slots.pdf_equivalent_anchor` is true.
   FAL-0012/FAL-0013 also retain their honest `pending:` recompute_script (not silently rewritten).
4. **Docs gate**: also requires `docs/SELECTION-FAL-INTERNAL-2026-12-19.md` with its freeze
   timestamp `2026-12-19T06:00:00Z` and I1–I4 sections.
5. **Poison case** unchanged: a PREREGISTERED row wearing a POST_HOC sentinel is rejected.