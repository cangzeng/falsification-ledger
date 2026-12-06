# FAL checker v0.2 — diff and boundary

**Upgrade date: 2026-12-06.** This is a versioned extension, not a silent edit. v0.1 remains on disk
as `checker/check_fal_v01.py`; v0.2 is `checker/check_fal_v02.py`.

## One enum change

```text
probe.channel: {CMB, 21cm, GW}  ->  {CMB, 21cm, GW, TASKFLOW}
```

The three astronomical channels are preserved unchanged. `TASKFLOW` admits pre-registered
predictions whose data source is a public judgment/task-flow ledger, not a telescope. The
constitution (window and threshold frozen before data) is unchanged.

## Canonical source rule for PDF-derived prophecies

A PDF cannot be opened as a text file by the line/quote checker. The fix is canonicalization:

1. extract the prophecy paragraph from the PDF with a pinned extraction tool;
2. write the whitespace-normalized paragraph to `sources/<prophecy-id>.txt`;
3. the row anchors at `sources/<id>.txt@<commit>:"<literal prefix>"`;
4. the PDF path, sha256 and page travel in `source_anchor.pdf_*` fields, so the canonical text
   remains checkable and the PDF remains the authority.

This is the same move used by `cnet-protocol` for PDF/docx source canonicalization.

## Threshold sovereignty

The primary threshold is the paper's own frozen value:
`-0.3` (J2-1), `5%–40%` (J2-2), `+0.4` (J3-1), `5pp` (J3-2). The 5σ field is the measurement
method (significance), not a replacement threshold. The row's `threshold.definition` names both.

## Registration date

`registered_at = 2026-12-05T20:02:00+08:00`, the PDF footer's original freeze date, not the
intake date. This is what makes the rows PREREGISTERED rather than POST_HOC.

## Honest boundary

v0.2 does not make a judgment prediction true. It only lets the court accept a pre-registered
task-flow prophecy whose window and threshold were frozen before data. The four rows stay
`AWAITING_DATA`; `probe_watch` is still false until a watcher is actually attached.
