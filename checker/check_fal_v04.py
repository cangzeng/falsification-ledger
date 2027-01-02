#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_fal_v04.py — checker for the falsification-ledger, v0.4.

Extends v0.2 without loosening the constitution:
- channels add LEDGER-INTERNAL (internal-audit self-predictions, docs/SELECTION-FAL-INTERNAL-2026-12-19.md)
  and external-literature-watch (legacy FAL-0012/0013 text-track rows);
- LEDGER-INTERNAL rows must pin tools/ledger_probe.py@HEAD and declare probe metric/comparator/target;
- anchors with line=null are accepted only when pdf_equivalent_anchor is present and
  protocol_slots.pdf_equivalent_anchor is true (legacy text-track rows);
- preregistration_completeness gate: past the effective cutoff a PREREGISTERED row must
  declare numeric_threshold_frozen, object_list_frozen, counts, unblinding_blocked, and a
  status; placeholders in the frozen fields are scanned and block FULLY_FROZEN claims.

Exit 0 accept / exit 1 reject. Stdlib only.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

STATES = ("PREREGISTERED", "AWAITING_DATA", "ADJUDICATING", "SURVIVED", "FALSIFIED")
TERMINAL = ("SURVIVED", "FALSIFIED")
SLOTS = ("threshold_recompute_receipt", "probe_watch", "external_recompute", "pdf_equivalent_anchor")
BEACON = "FAL-0001"
FREEZE = "2026-12-05T21:06:00+08:00"
INTERNAL_FREEZE = "2026-12-19T06:00:00Z"
EXTERNAL_FREEZE = "2026-12-19T08:00:00Z"
CHANNELS = ("CMB", "21cm", "GW", "TASKFLOW", "LEDGER-INTERNAL", "external-literature-watch", "external-evidence-watch")
PREREG_SCHEMA = "fal-preregistration-completeness/v1"
PREREG_STATUSES = ("FULLY_FROZEN", "INCOMPLETE_OBJECT_LIST", "DESIGN_ONLY")
PREREG_EFFECTIVE = "2027-01-03T00:00:00+08:00"
PLACEHOLDER_PATTERNS = (
    ("date per the rulebook", re.compile(r"date\s+per\s+the\s+rulebook", re.I)),
    ("placeholder", re.compile(r"placeholder", re.I)),
    ("占位符", re.compile(r"占位符")),
    ("tbd", re.compile(r"\btbd\b", re.I)),
    ("todo", re.compile(r"\btodo\b", re.I)),
    ("待补", re.compile(r"待补")),
)


def fail(msg):
    print("CHECK REJECT: " + msg)
    sys.exit(1)


def load_rows(rows_dir):
    rows = {}
    for p in sorted(glob.glob(os.path.join(rows_dir, "*.json"))):
        r = json.load(open(p, encoding="utf-8"))
        rid = r.get("prophecy_id")
        if not rid:
            fail(p + ": prophecy_id missing")
        if rid != os.path.basename(p)[:-5]:
            fail(rid + ": filename != prophecy_id")
        if rid in rows:
            fail(rid + ": duplicate prophecy_id")
        rows[rid] = r
    return rows


def state_machine(rid, r):
    st = r.get("verdict_state")
    if st not in STATES:
        fail(rid + ": illegal verdict_state " + repr(st))
    hist = r.get("history") or []
    if not hist:
        fail(rid + ": history empty")
    first = str(hist[0].get("event", ""))
    if first not in ("preregistered", "post_hoc_registered"):
        fail(rid + ": first history event must be a registration event")
    prev = "PREREGISTERED"
    for h in hist:
        if "timestamp" not in h or "event" not in h:
            fail(rid + ": history entry lacks timestamp/event")
        if h.get("event") == "state_transition":
            nxt = h.get("to")
            legal = (prev == "PREREGISTERED" and nxt == "AWAITING_DATA") or \
                    (prev == "AWAITING_DATA" and nxt == "ADJUDICATING") or \
                    (prev == "ADJUDICATING" and nxt in TERMINAL) or \
                    (nxt == prev and prev in TERMINAL)
            if not legal:
                fail(rid + ": illegal transition %s->%s" % (prev, nxt))
            prev = nxt
        elif h.get("event") == "reversal":
            if prev not in TERMINAL:
                fail(rid + ": reversal only from terminal state")
            prev = "AWAITING_DATA"
    if prev != st:
        fail(rid + ": history ends at %s but verdict_state is %s" % (prev, st))


def constitution(rid, r):
    fw = r.get("frozen_window") or {}
    reg = fw.get("registered_at")
    unblur = fw.get("data_unblinding_at")
    if not reg or not unblur:
        fail(rid + ": dual timestamps missing (constitution article 1)")
    cls = r.get("registration_class")
    tier = r.get("evidence_tier")
    if cls == "PREREGISTERED":
        if tier != "L1":
            fail(rid + ": PREREGISTERED must be evidence_tier L1")
        if fw.get("data_release_status") != "AWAITING_DATA":
            fail(rid + ": PREREGISTERED requires AWAITING_DATA")
        sentinel = "FUTURE_UNOBSERVED_AS_OF_" + reg
        if unblur != sentinel:
            fail(rid + ": PREREGISTERED data_unblinding_at sentinel mismatch")
        if r.get("post_hoc_reason"):
            fail(rid + ": PREREGISTERED must not carry post_hoc_reason")
    elif cls == "POST_HOC":
        if tier not in ("L2", "L3"):
            fail(rid + ": POST_HOC must demote evidence_tier to L2/L3")
        if fw.get("data_release_status") != "DATA_SEEN":
            fail(rid + ": POST_HOC requires DATA_SEEN")
        sentinel = "BEFORE_" + reg
        if unblur != sentinel:
            fail(rid + ": POST_HOC data_unblinding_at sentinel mismatch")
        if not str(r.get("post_hoc_reason") or "").strip():
            fail(rid + ": POST_HOC requires post_hoc_reason")
    else:
        fail(rid + ": illegal registration_class " + repr(cls))
    if str(reg)[:10] < FREEZE[:10]:
        fail(rid + ": registered before the preregistered selection file was frozen")
    if (r.get("probe") or {}).get("channel") == "LEDGER-INTERNAL" and str(reg)[:10] < INTERNAL_FREEZE[:10]:
        fail(rid + ": LEDGER-INTERNAL row registered before its selection file was frozen")
    if (r.get("probe") or {}).get("channel") == "external-evidence-watch" and str(reg)[:10] < EXTERNAL_FREEZE[:10]:
        fail(rid + ": external-evidence-watch row registered before its selection file was frozen")


def _parse_ts(value):
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _scan_placeholders(obj, path=""):
    """Return deterministic placeholder hits in the frozen fields of a row."""
    hits = []
    if isinstance(obj, str):
        for label, rx in PLACEHOLDER_PATTERNS:
            if rx.search(obj):
                hits.append({"field": path, "marker": label})
    elif isinstance(obj, dict):
        for k in sorted(obj):
            if path == "" and k not in ("frozen_window", "threshold", "probe"):
                continue
            if path in ("frozen_window", "threshold", "probe") and k in ("recompute_script", "backend_declaration"):
                # scripts and pinnings are checked elsewhere; scanner targets human-readable freeze fields
                if path != "frozen_window":
                    continue
            hits.extend(_scan_placeholders(obj[k], k if path == "" else path + "." + k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(_scan_placeholders(v, "%s[%d]" % (path, i)))
    return hits


def preregistration_completeness_errors(rid, r):
    """Validate the preregistration completeness metadata when present or required."""
    errors = []
    block = r.get("preregistration_completeness")
    reg_raw = (r.get("frozen_window") or {}).get("registered_at")
    reg_ts = _parse_ts(reg_raw)
    eff_ts = _parse_ts(PREREG_EFFECTIVE)
    required = (r.get("registration_class") == "PREREGISTERED" and
                reg_ts is not None and eff_ts is not None and reg_ts >= eff_ts)
    if block is None:
        if required:
            errors.append(rid + ": preregistration_completeness missing for PREREGISTERED row at/after " + PREREG_EFFECTIVE)
        return errors
    if not isinstance(block, dict):
        return [rid + ": preregistration_completeness must be an object"]
    if block.get("schema") != PREREG_SCHEMA:
        errors.append(rid + ": preregistration_completeness.schema must be " + PREREG_SCHEMA)
    status = block.get("status")
    if status not in PREREG_STATUSES:
        errors.append(rid + ": preregistration_completeness.status illegal " + repr(status))
    for k in ("numeric_threshold_frozen", "object_list_frozen", "unblinding_blocked"):
        if not isinstance(block.get(k), bool):
            errors.append(rid + ": preregistration_completeness.%s must be bool" % k)
    counts = {}
    for k in ("object_count_declared", "object_count_frozen"):
        v = block.get(k)
        if v is not None and (not isinstance(v, int) or isinstance(v, bool) or v < 0):
            errors.append(rid + ": preregistration_completeness.%s must be a non-negative integer or null" % k)
        counts[k] = v
    hits = _scan_placeholders(r)
    if hits and status == "FULLY_FROZEN":
        errors.append(rid + ": FULLY_FROZEN contradicts placeholder scan hits: " +
                      ", ".join(sorted({h["field"] + ":" + h["marker"] for h in hits})))
    numeric = block.get("numeric_threshold_frozen")
    obj_frozen = block.get("object_list_frozen")
    blocked = block.get("unblinding_blocked")
    declared = counts.get("object_count_declared")
    frozen = counts.get("object_count_frozen")
    if isinstance(declared, int) and isinstance(frozen, int) and frozen > declared:
        errors.append(rid + ": object_count_frozen cannot exceed object_count_declared")
    if status == "FULLY_FROZEN":
        if numeric is not True or obj_frozen is not True:
            errors.append(rid + ": FULLY_FROZEN requires numeric_threshold_frozen=true and object_list_frozen=true")
        if blocked is not False:
            errors.append(rid + ": FULLY_FROZEN requires unblinding_blocked=false")
        if not (isinstance(declared, int) and declared > 0 and frozen == declared):
            errors.append(rid + ": FULLY_FROZEN requires positive declared count equal to frozen count")
    elif status == "DESIGN_ONLY":
        if numeric is True and obj_frozen is True:
            errors.append(rid + ": DESIGN_ONLY cannot claim both numeric threshold and object list frozen")
        if blocked is not True:
            errors.append(rid + ": DESIGN_ONLY requires unblinding_blocked=true")
    elif status == "INCOMPLETE_OBJECT_LIST":
        if numeric is not True:
            errors.append(rid + ": INCOMPLETE_OBJECT_LIST requires numeric_threshold_frozen=true")
        if obj_frozen is not False:
            errors.append(rid + ": INCOMPLETE_OBJECT_LIST requires object_list_frozen=false")
        if not (isinstance(declared, int) and declared > 0 and isinstance(frozen, int) and 0 <= frozen < declared):
            errors.append(rid + ": INCOMPLETE_OBJECT_LIST requires 0 <= frozen < declared")
        if blocked is not True:
            errors.append(rid + ": INCOMPLETE_OBJECT_LIST requires unblinding_blocked=true")
        if not hits:
            errors.append(rid + ": INCOMPLETE_OBJECT_LIST requires a placeholder scan hit in frozen fields")
    if (numeric is not True or obj_frozen is not True) and blocked is not True:
        errors.append(rid + ": non-frozen numeric/object field requires unblinding_blocked=true")
    return errors


def preregistration_completeness(rid, r):
    for err in preregistration_completeness_errors(rid, r):
        fail(err)


def row_gate(rid, r):
    if not rid.startswith("FAL-") or not rid[4:].isdigit():
        fail(rid + ": falsification court requires FAL-#### ids")
    if not str(r.get("prophecy_statement") or "").strip():
        fail(rid + ": prophecy_statement missing")
    anchor = r.get("source_anchor") or {}
    for k in ("path", "quote", "source_frozen_at"):
        if not anchor.get(k):
            fail(rid + ": source_anchor.%s missing" % k)
    ps = r.get("protocol_slots") or {}
    line = anchor.get("line")
    if line is not None:
        src = anchor["path"]
        if not os.path.exists(src):
            fail(rid + ": source_anchor path unreachable: " + src)
        text = open(src, encoding="utf-8").read()
        lines = text.splitlines()
        n = int(line)
        if n < 1 or n > len(lines):
            fail(rid + ": source line out of range")
        if str(anchor["quote"]) not in lines[n - 1]:
            fail(rid + ": source quote not literal substring of source line")
    else:
        if not anchor.get("pdf_equivalent_anchor") or ps.get("pdf_equivalent_anchor") is not True:
            fail(rid + ": line=null requires a verified pdf_equivalent_anchor slot")
    th = r.get("threshold") or {}
    if float(th.get("sigma_threshold", 0)) < 5.0:
        fail(rid + ": sigma_threshold below 5.0")
    probe = r.get("probe") or {}
    channel = probe.get("channel")
    if channel not in CHANNELS:
        fail(rid + ": probe.channel must be one of " + "/".join(CHANNELS))
    if not probe.get("probe_status"):
        fail(rid + ": probe_status missing")
    if channel == "LEDGER-INTERNAL":
        if th.get("recompute_script") != "tools/ledger_probe.py@HEAD":
            fail(rid + ": LEDGER-INTERNAL recompute_script must pin tools/ledger_probe.py@HEAD")
        for k in ("metric", "comparator", "target"):
            if k not in probe or probe[k] in (None, ""):
                fail(rid + ": LEDGER-INTERNAL probe.%s missing" % k)
        if probe.get("comparator") not in (">=", "<=", "=="):
            fail(rid + ": unsupported comparator " + repr(probe.get("comparator")))
    elif channel == "external-evidence-watch":
        rs = str(th.get("recompute_script") or "")
        if not (rs.startswith("tools/") and rs.endswith("@HEAD")):
            fail(rid + ": external-evidence-watch recompute_script must pin tools/<probe>.py@HEAD")
        for k in ("metric", "comparator", "target", "evidence_package"):
            if k not in probe or probe[k] in (None, ""):
                fail(rid + ": external-evidence-watch probe.%s missing" % k)
        if probe.get("comparator") not in (">=", "<=", "=="):
            fail(rid + ": unsupported comparator " + repr(probe.get("comparator")))
    else:
        rs = th.get("recompute_script")
        if rs != "tools/threshold_recompute.py@HEAD":
            # legacy text-track rows FAL-0012/0013 predate the shared threshold harness and
            # honestly carry pending:*; keep them visible rather than silently rewriting them
            if not (channel == "external-literature-watch" and str(rs).startswith("pending:")):
                fail(rid + ": recompute_script must pin tools/threshold_recompute.py@HEAD")
    shapes = r.get("refutation_shape")
    if not isinstance(shapes, list) or len(shapes) < 2:
        fail(rid + ": refutation_shape needs at least two branches")
    be = r.get("backend_declaration") or {}
    if not be.get("python") or not be.get("seed"):
        fail(rid + ": backend_declaration missing pinned python/seed")
    for k in SLOTS:
        if k not in ps or not isinstance(ps[k], bool):
            fail(rid + ": protocol_slots.%s missing or not bool" % k)
    state_machine(rid, r)
    constitution(rid, r)
    preregistration_completeness(rid, r)


def docs_gate(base):
    sel = os.path.join(base, "docs", "SELECTION-FALSIFICATION.md")
    sch = os.path.join(base, "docs", "ROW-SCHEMA-FAL.md")
    isel = os.path.join(base, "docs", "SELECTION-FAL-INTERNAL-2026-12-19.md")
    esel = os.path.join(base, "docs", "SELECTION-FAL-EXTERNAL-EVIDENCE-2026-12-19.md")
    for p in (sel, sch, isel, esel):
        if not os.path.exists(p):
            fail("pre-registered selection or schema file missing: " + os.path.basename(p))
    s = open(sel, encoding="utf-8").read()
    if FREEZE not in s:
        fail("selection criteria not frozen at " + FREEZE)
    for k in ("S1", "S2", "S3", "S4", "POST-HOC"):
        if k not in s:
            fail("selection criteria lack " + k)
    si = open(isel, encoding="utf-8").read()
    if INTERNAL_FREEZE not in si:
        fail("internal selection criteria not frozen at " + INTERNAL_FREEZE)
    for k in ("I1", "I2", "I3", "I4"):
        if k not in si:
            fail("internal selection criteria lack " + k)
    se = open(esel, encoding="utf-8").read()
    if EXTERNAL_FREEZE not in se:
        fail("external evidence selection criteria not frozen at " + EXTERNAL_FREEZE)
    for k in ("E1", "E2", "E3", "E4"):
        if k not in se:
            fail("external evidence selection criteria lack " + k)
    d = open(sch, encoding="utf-8").read()
    for k in ("registered_at", "data_unblinding_at", "sigma_threshold", "probe_status"):
        if k not in d:
            fail("schema lacks " + k)
    print("SCHEMA GATE: PASS falsification-row-schema@local docs/ROW-SCHEMA-FAL.md + SELECTION-FALSIFICATION.md + SELECTION-FAL-INTERNAL-2026-12-19.md + SELECTION-FAL-EXTERNAL-EVIDENCE-2026-12-19.md")


def scoreboard(rows):
    if not rows:
        fail("rows/ is empty: an empty court cannot produce a valid scoreboard")
    if BEACON not in rows:
        fail("beacon row " + BEACON + " missing")
    counts = {}
    for rid, r in rows.items():
        counts[r["verdict_state"]] = counts.get(r["verdict_state"], 0) + 1
        print("  %-10s %-14s %s" % (rid, r["verdict_state"], r["registration_class"]))
    print("VERDICT STATES", json.dumps(counts, ensure_ascii=False, sort_keys=True))


def selftest():
    cases = []

    def check_case(name, cond):
        cases.append((name, bool(cond)))

    def row(registered="2027-01-02T16:52:03+08:00", block=None, observation="ten structural-break event windows"):
        r = {
            "registration_class": "PREREGISTERED",
            "frozen_window": {"registered_at": registered, "observation_window": observation},
            "threshold": {"definition": "frozen binary predicate"},
            "probe": {"channel": "external-literature-watch", "mission": "fixture"},
        }
        if block is not None:
            r["preregistration_completeness"] = block
        return r

    full = {
        "schema": PREREG_SCHEMA, "status": "FULLY_FROZEN",
        "numeric_threshold_frozen": True, "object_list_frozen": True,
        "object_count_declared": 5, "object_count_frozen": 5,
        "unblinding_blocked": False,
    }
    design = {
        "schema": PREREG_SCHEMA, "status": "DESIGN_ONLY",
        "numeric_threshold_frozen": False, "object_list_frozen": False,
        "object_count_declared": 0, "object_count_frozen": 0,
        "unblinding_blocked": True,
    }
    incomplete = {
        "schema": PREREG_SCHEMA, "status": "INCOMPLETE_OBJECT_LIST",
        "numeric_threshold_frozen": True, "object_list_frozen": False,
        "object_count_declared": 10, "object_count_frozen": 3,
        "unblinding_blocked": True,
    }
    check_case("FULLY_FROZEN clean row passes",
               not preregistration_completeness_errors("FAL-X", row(block=full)))
    check_case("FULLY_FROZEN with placeholder text rejected",
               bool(preregistration_completeness_errors(
                   "FAL-X", row(block=full, observation="L04-L10 Date per the rulebook"))))
    check_case("future PREREGISTERED without block rejected",
               bool(preregistration_completeness_errors(
                   "FAL-X", row(registered="2027-01-04T00:00:00+08:00"))))
    check_case("legacy pre-cutoff PREREGISTERED without block allowed",
               not preregistration_completeness_errors(
                   "FAL-X", row(registered="2026-12-20T00:00:00+08:00")))
    check_case("DESIGN_ONLY blocked row passes",
               not preregistration_completeness_errors("FAL-X", row(block=design)))
    bad_design = dict(design, unblinding_blocked=False)
    check_case("DESIGN_ONLY with unblinding_blocked=false rejected",
               bool(preregistration_completeness_errors("FAL-X", row(block=bad_design))))
    check_case("INCOMPLETE_OBJECT_LIST with placeholder pass",
               not preregistration_completeness_errors(
                   "FAL-X", row(block=incomplete, observation="L04-L10 placeholders remain")))
    check_case("INCOMPLETE_OBJECT_LIST without placeholder scan hit rejected",
               bool(preregistration_completeness_errors("FAL-X", row(block=incomplete))))
    bad_full = dict(full, numeric_threshold_frozen=False)
    check_case("FULLY_FROZEN with numeric=false rejected",
               bool(preregistration_completeness_errors("FAL-X", row(block=bad_full))))
    bad_count = dict(full, object_count_frozen=6)
    check_case("FULLY_FROZEN with count mismatch rejected",
               bool(preregistration_completeness_errors("FAL-X", row(block=bad_count))))
    bad = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print("  %s %s" % ("PASS" if ok else "FAIL", n))
    print("SELFTEST %s %d/%d" % ("OK" if not bad else "FAIL", len(cases) - len(bad), len(cases)))
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--rows")
    ap.add_argument("--poison", action="store_true", help="inject a post-hoc row wearing PREREGISTERED evidence; must be CAUGHT")
    ap.add_argument("--selftest", action="store_true", help="run preregistration-completeness fixture cases")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    base = a.base
    rows_dir = a.rows or os.path.join(base, "rows")
    docs_gate(base)
    rows = load_rows(rows_dir)
    if a.poison:
        rows[BEACON]["frozen_window"]["data_unblinding_at"] = \
            "BEFORE_" + rows[BEACON]["frozen_window"]["registered_at"]
        print("POISON_INJECTED", BEACON, "pre-registration wearing a post-hoc sentinel")
    for rid, r in sorted(rows.items()):
        row_gate(rid, r)
    scoreboard(rows)
    print("CHECKER FALSIFICATION v0.4 DONE.")
    return 0


if __name__ == "__main__":
    sys.exit(main())