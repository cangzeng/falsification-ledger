# RECEIPT — the veto rule leaks at the exact boundary (FAL-0001..0011)

**Date**: 2026-12-12 (Asia/Shanghai)  **Actor**: external agent session (owner-authorised), trailer `Agent: cangzeng-side <no key>`
**Scope**: `tools/threshold_recompute.py` (the single recompute script shared by all 11 verdict cards) and
`rows/FAL-0012.json` (a second, independent defect found while checking the schema gate)
**Status of this file**: a finding with a reproducer. No row and no feed was edited (§5).

## 1. Finding

The frozen rule is exact:

```
|observed - predicted| / sigma_measured >= sigma_threshold  -> FALSIFIED
otherwise                                                  -> SURVIVED_RECEIPT
```

`recompute()` evaluates it in binary floating point and compares the **unrounded** float. When the reading equals
the threshold exactly, the float expression can land one ulp below it and the card returns `SURVIVED_RECEIPT`
where the rule says `FALSIFIED`. The leak has exactly one direction: a false SURVIVED, i.e. the lenient side, the
side that lets a falsified prophecy live. Judgment 0's discipline ("discrete exact arithmetic decides; floats are
evidence channel only") is precisely what this violates.

## 2. Pinned run (verbatim, unedited)

```
$ python tools/exact_threshold_recompute.py
MISJUDGE boundary observed=0.3 predicted=0.1 sigma=0.04 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT
MISJUDGE boundary observed=-1.3 predicted=-1.7 sigma=0.08 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT
MISJUDGE boundary observed=-0.65 predicted=-1.7 sigma=0.21 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT
MISJUDGE boundary observed=7.05 predicted=5.5 sigma=0.31 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT
MISJUDGE boundary observed=2.55 predicted=0.9 sigma=0.33 threshold=5.0 exact_reading=5 float_reading=4.999999999999999 exact=FALSIFIED float=SURVIVED_RECEIPT
SUMMARY cases=40 boundary=30 controls=10 misjudged=5 boundary_misjudged=5 control_misjudged=0
OK exact-veto-audit cases=40 misjudged=5 boundary_misjudged=5 control_misjudged=0
trace_sha256=6b28bf4f324d517e518d7477c96736b9167415d842271a64684f69ed32dcccc1
```

exit code `0`, interpreter `Python 3.12.7`, wall clock `0.13 s`.

**5 of 30 exact-boundary cases (16.7%) are misjudged; 0 of 10 off-boundary controls are.** Controls are
deliberate: readings 4.9σ and 5.1σ must keep their verdicts, and they do — so the defect is not "the audit
disagrees with the rule", it is the rule's own arithmetic at the equality point.

## 3. How the audit is built (and why it is not self-confirming)

* The case library is constructed in `decimal.Decimal`, so "reading = 5" is exact **by construction one level
  above the computation**: `observed := predicted + 5·sigma` in decimal, then the strings are handed to both paths.
* The float verdict is produced by **importing the pinned `recompute()` itself**, not by a reimplementation —
  the same function `tools/threshold_recompute.py --input ...` calls.
* The exact verdict uses `fractions.Fraction(decimal_string)`, which is exact for terminating decimals: no
  epsilon, no rounding, no tolerance parameter anywhere.
* Both readings are printed for every disagreement, so a reader can recompute any line by hand.
* The pinned module is hashed into the trace (`86be22a826304ad77ac1b5d24bd35aecf2ceb1c58d3d0c1080eb193af7a2b4cc`,
  identical to the `script_sha256` in the feed receipts — the clone is clean, no CRLF contamination).

## 4. Suggested patch (registrar)

Decide on exact decimal arithmetic and never compare floats:

```python
from decimal import Decimal
def recompute(p):                      # p carries decimal STRINGS, not floats
    o, pr, s, t = (Decimal(str(p[k])) for k in
                   ("observed", "predicted", "sigma_measured", "sigma_threshold"))
    reading = abs(o - pr) / s
    verdict = "FALSIFIED" if reading >= t else "SURVIVED_RECEIPT"
```

Two consequences worth stating before anyone merges it: (a) every existing `receipt.trace_sha256` in the 11 rows
is a hash over a canonical JSON that includes float formatting, so the hashes change and the rows must be re-run
as a batch, not one by one; (b) `--self-test` must gain a boundary case, otherwise the fuzz pair
(pass 0.0σ / reject 6.0σ) can never see this defect — the current self-test is green on a broken veto.

## 5. Second finding — FAL-0012 cannot pass the schema gate as registered

While running the gate: `python checker/check_fal_v02.py --rows rows`

```
SCHEMA GATE: PASS falsification-row-schema@local docs/ROW-SCHEMA-FAL.md + SELECTION-FALSIFICATION.md
CHECK REJECT: FAL-0012: source_anchor.line missing
```

The row declares `source_anchor.path = "algebraic-stability-cosmological-structure-corpus/QUESTIONS.md"` with
`line: null` and `quote: "Under frozen rule R9"`. Checked against the corpus at HEAD (QUESTIONS.md, 244 lines,
sha `6464cffe90b65963153ff7530faa0bd8894f7b47`):

* the quote **does not occur** in QUESTIONS.md at all — the nearest line is 157,
  `### AS-21 (D:Question 9.1, Remark 9.5) …`, which is a different remark (the row cites Remark 9.6);
* the quote **does** occur verbatim, exactly once, in the text track the row already records —
  `attachments/text/AS-D.md`, **line 1397**:
  `Remark 9.6 (External Ledger Registration 9.1). Under frozen rule R9 (one-to-one correspondence between compactification topological invariants and the chiral algebra number), …`

So the registered anchor points at the wrong file, and the gate is red for the whole register because of it. The
honest repair is to move `source_anchor.path` to the text track and set `line: 1397` (the row's own
`pdf_equivalent_anchor` already names that file and commit) — **not** to leave `line: null` and not to invent a
line inside QUESTIONS.md. This receipt records the fact; the edit is the registrar's.

## 6. Honest residue

1. The audit proves the defect on 30 constructed cases. It does **not** estimate how many of the 11 registered
   cards would actually change verdict when data arrives — that depends on readings nobody has yet.
2. The controls cover 4.9σ and 5.1σ only; readings between 4.9 and 5.0 were not swept, so the *density* of the
   boundary band is not measured here.
3. Both findings are implementation-layer. Neither says anything about whether any prophecy is true.
4. No row, no feed, no `protocol_slots.external_recompute` bit was flipped: a slot fill is a registrar merge plus
   a `feed/falsification.json` rebuild (rule 10).
