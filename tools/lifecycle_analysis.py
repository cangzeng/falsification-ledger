#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lifecycle_analysis.py — state-graph closed-class and operational exit readout.

Two separate readings are produced so "waiting for data" is never confused with a
broken state machine:

1. Structural graph reading: SCCs / bottom SCCs of the legal state graph, with and
   without the terminal-state REVERSAL appeal edge.
2. Operational reading: where the rows actually sit, how many observed transitions
   leave the occupied state, how many rows have entered a terminal state, how many
   PREREGISTERED rows have lost their FUTURE_UNOBSERVED_AS_OF sentinel, and whether
   the anytime-valid ledger trigger is ACTIVE or INACTIVE.

The COMMON_* constants mirror checker/check_fal_v04.py's state machine; the tool
does not change any row, score, or verdict.

Usage:
  python tools/lifecycle_analysis.py --root . --write
  python tools/lifecycle_analysis.py --root . --check
  python tools/lifecycle_analysis.py --selftest
"""
import argparse
import collections
import datetime
import glob
import hashlib
import json
import os
import sys

SCHEMA = "fal-lifecycle-analysis/v1"
OUT_REL = "data/lifecycle-analysis.json"
STATES = ("PREREGISTERED", "AWAITING_DATA", "ADJUDICATING", "SURVIVED", "FALSIFIED")
INITIAL = "PREREGISTERED"
OCCUPIED_FOCUS = "AWAITING_DATA"
TERMINAL = ("SURVIVED", "FALSIFIED")
NORMAL_EDGES = {
    "PREREGISTERED": ("AWAITING_DATA",),
    "AWAITING_DATA": ("ADJUDICATING",),
    "ADJUDICATING": ("SURVIVED", "FALSIFIED"),
    "SURVIVED": ("SURVIVED",),
    "FALSIFIED": ("FALSIFIED",),
}
REVERSAL_EDGES = {
    "SURVIVED": ("AWAITING_DATA",),
    "FALSIFIED": ("AWAITING_DATA",),
}
SENTINEL_PREFIX = "FUTURE_UNOBSERVED_AS_OF_"
POSTHOC_SENTINEL_PREFIX = "BEFORE_"


class LifecycleError(Exception):
    pass


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_ts(value):
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _merge_edges(include_reversal):
    edges = {s: set(NORMAL_EDGES.get(s, ())) for s in STATES}
    if include_reversal:
        for s, targets in REVERSAL_EDGES.items():
            edges[s].update(targets)
    return edges


def _sccs(adj):
    reach = {}
    for s in STATES:
        seen = {s}
        stack = list(adj[s])
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            stack.extend(adj[cur] - seen)
        reach[s] = seen
    comps = {}
    for s in STATES:
        comp = frozenset(t for t in STATES if t in reach[s] and s in reach[t])
        comps.setdefault(comp, None)
    return sorted([sorted(c) for c in comps], key=lambda c: (len(c), c)), reach


def _bottom_sccs(adj, comps):
    out = []
    for comp in comps:
        cset = set(comp)
        closed = True
        for s in comp:
            if any(t not in cset for t in adj[s]):
                closed = False
                break
        if closed:
            out.append(comp)
    return sorted(out, key=lambda c: (len(c), c))


def graph_analysis():
    normal_adj = _merge_edges(False)
    reversal_adj = _merge_edges(True)
    normal_comps, normal_reach = _sccs(normal_adj)
    reversal_comps, reversal_reach = _sccs(reversal_adj)
    normal_bottom = _bottom_sccs(normal_adj, normal_comps)
    reversal_bottom = _bottom_sccs(reversal_adj, reversal_comps)
    nonterminal_normal = [c for c in normal_bottom if not (set(c) & set(TERMINAL))]
    nonterminal_reversal = [c for c in reversal_bottom if not (set(c) & set(TERMINAL))]
    can_reach_terminal = {s: bool(normal_reach[s] & set(TERMINAL)) for s in STATES}
    reachable_from_initial = sorted(normal_reach[INITIAL])
    unreachable_from_initial = sorted(set(STATES) - set(reachable_from_initial))
    return {
        "states": list(STATES),
        "initial_state": INITIAL,
        "terminal_states": list(TERMINAL),
        "normal_edges": {s: sorted(t) for s, t in normal_adj.items()},
        "reversal_edges": {s: sorted(t) for s, t in REVERSAL_EDGES.items()},
        "normal_sccs": normal_comps,
        "normal_bottom_sccs": normal_bottom,
        "nonterminal_closed_classes_normal": nonterminal_normal,
        "reversal_sccs": reversal_comps,
        "reversal_bottom_sccs": reversal_bottom,
        "nonterminal_closed_classes_with_reversal": nonterminal_reversal,
        "states_can_reach_terminal": can_reach_terminal,
        "states_unable_to_reach_terminal": sorted(s for s, ok in can_reach_terminal.items() if not ok),
        "states_reachable_from_initial": reachable_from_initial,
        "states_unreachable_from_initial": unreachable_from_initial,
    }


def analyze_rows(rows):
    """rows: list of (filename, row_dict). Returns report dict (without sha)."""
    graph = graph_analysis()
    errors = []
    states = collections.Counter()
    classes = collections.Counter()
    unblinding_kinds = collections.Counter()
    observed_edges = collections.Counter()
    reversal_count = 0
    blocked_rows = []
    post_hoc_data_seen = []
    prereg_unblinded = []
    not_awaiting = []
    registered_ts = []
    registered_raw = []
    unknown_states = []

    for fn, r in rows:
        rid = r.get("prophecy_id") or os.path.basename(fn)[:-5]
        state = r.get("verdict_state")
        if state not in STATES:
            unknown_states.append(rid)
            errors.append(rid + ": unknown verdict_state " + repr(state))
            continue
        states[state] += 1
        if state != OCCUPIED_FOCUS:
            not_awaiting.append(rid)
        cls = r.get("registration_class")
        classes[cls] += 1
        fw = r.get("frozen_window") or {}
        unblur = str(fw.get("data_unblinding_at") or "")
        if unblur.startswith(SENTINEL_PREFIX):
            unblinding_kinds["future_sentinel"] += 1
        elif unblur.startswith(POSTHOC_SENTINEL_PREFIX):
            unblinding_kinds["post_hoc_sentinel"] += 1
        elif unblur:
            unblinding_kinds["concrete"] += 1
        else:
            unblinding_kinds["missing"] += 1
        release = fw.get("data_release_status")
        if cls == "POST_HOC" or release == "DATA_SEEN":
            post_hoc_data_seen.append(rid)
        if cls == "PREREGISTERED" and (not unblur.startswith(SENTINEL_PREFIX) or release != "AWAITING_DATA"):
            prereg_unblinded.append(rid)
        pcomp = r.get("preregistration_completeness") or {}
        if pcomp.get("unblinding_blocked") is True:
            blocked_rows.append(rid)
        raw_ts = fw.get("registered_at")
        ts = _parse_ts(raw_ts)
        if ts is not None:
            registered_ts.append(ts)
            registered_raw.append(str(raw_ts))

        hist = r.get("history") or []
        if not hist:
            errors.append(rid + ": history empty")
            continue
        prev = INITIAL
        for h in hist:
            if not isinstance(h, dict):
                errors.append(rid + ": history entry not object")
                continue
            ev = h.get("event")
            if ev == "state_transition":
                nxt = h.get("to")
                if nxt not in STATES:
                    errors.append(rid + ": illegal transition target " + repr(nxt))
                    continue
                legal = nxt in NORMAL_EDGES.get(prev, ())
                if not legal:
                    errors.append(rid + ": illegal transition %s->%s" % (prev, nxt))
                if legal:
                    observed_edges[(prev, nxt)] += 1
                prev = nxt
            elif ev == "reversal":
                if prev not in TERMINAL:
                    errors.append(rid + ": reversal only legal from terminal state, got " + str(prev))
                else:
                    observed_edges[(prev, OCCUPIED_FOCUS)] += 1
                    reversal_count += 1
                    prev = OCCUPIED_FOCUS
            elif h.get("from") in STATES and h.get("to") in STATES:
                # checker does not require from/to on non-state-transition events; if present,
                # validate as an explicit transition record only when the event is state_transition
                pass
        if prev != state:
            errors.append(rid + ": history ends at %s but verdict_state=%s" % (prev, state))

    occupied = sorted([s for s in STATES if states.get(s, 0) > 0])
    total = sum(states.values())
    exit_from_awaiting = sum(n for (a, b), n in observed_edges.items()
                             if a == OCCUPIED_FOCUS and b != OCCUPIED_FOCUS)
    observed_transitions = {
        "%s->%s" % (a, b): n for (a, b), n in sorted(observed_edges.items())
    }
    active_reasons = []
    if prereg_unblinded:
        active_reasons.append("PREREGISTERED row lost future sentinel: " + ",".join(sorted(prereg_unblinded)))
    if not_awaiting:
        active_reasons.append("row left AWAITING_DATA: " + ",".join(sorted(not_awaiting)))
    if exit_from_awaiting > 0:
        active_reasons.append("observed history leaves AWAITING_DATA: %d transitions" % exit_from_awaiting)
    trigger = "ACTIVE" if active_reasons else "INACTIVE"
    oldest_raw = newest_raw = None
    if registered_ts:
        oldest_raw = registered_raw[registered_ts.index(min(registered_ts))]
        newest_raw = registered_raw[registered_ts.index(max(registered_ts))]
    occupied_normal_closed = []
    for comp in graph["normal_bottom_sccs"]:
        if set(comp) & set(occupied):
            occupied_normal_closed.append(comp)
    alerts = []
    if exit_from_awaiting == 0 and states.get(OCCUPIED_FOCUS, 0):
        alerts.append("ZERO_OBSERVED_EXITS_FROM_AWAITING_DATA")
    if post_hoc_data_seen:
        alerts.append("POST_HOC_DATA_SEEN_LEGACY:" + ",".join(sorted(post_hoc_data_seen)))
    if blocked_rows:
        alerts.append("PREREG_COMPLETENESS_BLOCKED:" + ",".join(sorted(blocked_rows)))
    report = {
        "schema": SCHEMA,
        "state_graph": graph,
        "operational": {
            "total_rows": total,
            "state_counts": {s: states.get(s, 0) for s in STATES if states.get(s, 0)},
            "occupied_states": occupied,
            "occupied_state_fraction": {
                s: round(states.get(s, 0) / total, 4) if total else 0.0 for s in occupied
            },
            "registration_class_counts": {k: classes[k] for k in sorted(classes) if k},
            "observed_transitions": observed_transitions,
            "observed_transition_total": sum(observed_edges.values()),
            "observed_reversal_count": reversal_count,
            "observed_exits_from_awaiting_data": exit_from_awaiting,
            "observed_terminal_rows": states.get("SURVIVED", 0) + states.get("FALSIFIED", 0),
            "unblinding_field_kinds": {k: unblinding_kinds[k] for k in sorted(unblinding_kinds)},
            "future_sentinel_rows": unblinding_kinds.get("future_sentinel", 0),
            "concrete_unblinding_rows": unblinding_kinds.get("concrete", 0),
            "post_hoc_data_seen_rows": sorted(post_hoc_data_seen),
            "preregistered_unblinded_rows": sorted(prereg_unblinded),
            "preregistration_completeness_blocked_rows": sorted(blocked_rows),
            "rows_not_in_awaiting_data": sorted(not_awaiting),
            "oldest_registered_at": oldest_raw,
            "newest_registered_at": newest_raw,
        },
        "closed_class_reading": {
            "normal_bottom_sccs": graph["normal_bottom_sccs"],
            "nonterminal_closed_classes_normal": graph["nonterminal_closed_classes_normal"],
            "reversal_bottom_sccs": graph["reversal_bottom_sccs"],
            "nonterminal_closed_classes_with_reversal": graph["nonterminal_closed_classes_with_reversal"],
            "states_unable_to_reach_terminal": graph["states_unable_to_reach_terminal"],
            "occupied_states_that_are_normal_bottom_sccs": occupied_normal_closed,
            "is_occupied_state_a_closed_class_normal": bool(occupied_normal_closed),
            "reading": ("AWAITING_DATA is not a graph closed class; it is a transitory state "
                        "with a legal outgoing edge to ADJUDICATING and zero observed exits in the row history."
                        if OCCUPIED_FOCUS in occupied and not occupied_normal_closed else
                        "occupied state intersects a normal bottom SCC"),
        },
        "anytime_valid_ledger": {
            "trigger_rule": ("ACTIVE if any PREREGISTERED row loses the FUTURE_UNOBSERVED_AS_OF sentinel, "
                             "any row leaves AWAITING_DATA, or any observed history transition leaves AWAITING_DATA"),
            "trigger_state": trigger,
            "trigger_reasons": active_reasons,
            "legacy_data_seen_rows": sorted(post_hoc_data_seen),
            "legacy_data_seen_policy_note": ("POST_HOC rows with DATA_SEEN are reported separately; "
                                             "they do not flip the PREREGISTERED unblinding trigger by themselves"),
        },
        "alerts": alerts,
        "errors": errors,
        "checks": {
            "all_rows_state_valid": not unknown_states,
            "all_history_transitions_legal": not any("illegal transition" in e or "history ends" in e or "history empty" in e for e in errors),
            "all_states_can_reach_terminal": not graph["states_unable_to_reach_terminal"],
            "no_nonterminal_closed_class_normal": not graph["nonterminal_closed_classes_normal"],
            "no_nonterminal_closed_class_with_reversal": not graph["nonterminal_closed_classes_with_reversal"],
            "pass": not errors and not graph["states_unable_to_reach_terminal"]
                    and not graph["nonterminal_closed_classes_normal"]
                    and not graph["nonterminal_closed_classes_with_reversal"],
        },
        "pass": not errors and not graph["states_unable_to_reach_terminal"]
                and not graph["nonterminal_closed_classes_normal"]
                and not graph["nonterminal_closed_classes_with_reversal"],
    }
    return report


def build_report(root, rows_dir=None):
    root = os.path.abspath(root)
    rdir = rows_dir or os.path.join(root, "rows")
    files = sorted(glob.glob(os.path.join(rdir, "*.json")))
    if not files:
        raise LifecycleError("no rows found in " + rdir)
    rows = []
    for p in files:
        try:
            rows.append((p, json.load(open(p, encoding="utf-8"))))
        except Exception as exc:
            raise LifecycleError("%s: parse error: %s" % (os.path.basename(p), exc))
    report = analyze_rows(rows)
    if not report["pass"]:
        raise LifecycleError("; ".join(report["errors"][:5] or ["lifecycle check failed"]))
    return report


def selftest():
    cases = []

    def check_case(name, cond):
        cases.append((name, bool(cond)))

    g = graph_analysis()
    check_case("normal bottom SCCs are terminal singletons only",
               g["normal_bottom_sccs"] == [["FALSIFIED"], ["SURVIVED"]])
    check_case("no nonterminal closed class in normal graph",
               not g["nonterminal_closed_classes_normal"])
    check_case("no nonterminal closed class with reversal edges",
               not g["nonterminal_closed_classes_with_reversal"])
    check_case("all states reach terminal", not g["states_unable_to_reach_terminal"])
    check_case("all states reachable from initial", not g["states_unreachable_from_initial"])

    def mkrow(rid="FAL-9001", state="AWAITING_DATA", cls="PREREGISTERED",
              unblur="FUTURE_UNOBSERVED_AS_OF_2027-01-02T00:00:00+08:00",
              release="AWAITING_DATA", blocked=False, hist=None):
        if hist is None:
            hist = [
                {"event": "preregistered" if cls == "PREREGISTERED" else "post_hoc_registered"},
                {"event": "state_transition", "from": "PREREGISTERED", "to": "AWAITING_DATA"},
            ]
        r = {
            "prophecy_id": rid, "verdict_state": state, "registration_class": cls,
            "frozen_window": {"registered_at": "2027-01-02T00:00:00+08:00",
                              "data_unblinding_at": unblur, "data_release_status": release},
            "history": hist,
        }
        if blocked:
            r["preregistration_completeness"] = {"unblinding_blocked": True}
        return (rid + ".json", r)

    rep = analyze_rows([mkrow()])
    check_case("all-awaiting fixture trigger INACTIVE",
               rep["anytime_valid_ledger"]["trigger_state"] == "INACTIVE")
    check_case("all-awaiting fixture not marked closed class",
               rep["closed_class_reading"]["is_occupied_state_a_closed_class_normal"] is False and
               rep["operational"]["observed_exits_from_awaiting_data"] == 0)
    rep2 = analyze_rows([mkrow(unblur="2027-02-01T00:00:00+08:00")])
    check_case("concrete unblinding date flips trigger ACTIVE",
               rep2["anytime_valid_ledger"]["trigger_state"] == "ACTIVE")
    rep3 = analyze_rows([mkrow(cls="POST_HOC", release="DATA_SEEN",
                               unblur="BEFORE_2027-01-02T00:00:00+08:00")])
    check_case("legacy POST_HOC DATA_SEEN reported but does not flip strict trigger",
               rep3["anytime_valid_ledger"]["trigger_state"] == "INACTIVE" and
               rep3["operational"]["post_hoc_data_seen_rows"] == ["FAL-9001"])
    bad_hist = [{"event": "preregistered"},
                {"event": "state_transition", "from": "PREREGISTERED", "to": "SURVIVED"}]
    rep_bad = analyze_rows([mkrow(hist=bad_hist)])
    check_case("illegal history transition rejected", bool(rep_bad["errors"]) and not rep_bad["pass"])

    bad = [n for n, ok in cases if not ok]
    for n, ok in cases:
        print("  %s %s" % ("PASS" if ok else "FAIL", n))
    print("SELFTEST %s %d/%d" % ("OK" if not bad else "FAIL", len(cases) - len(bad), len(cases)))
    return 0 if not bad else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--root", dest="root_opt", default=None)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.write and not a.check:
        ap.error("choose --write, --check, or --selftest")
    root = os.path.abspath(a.root_opt or a.root)
    try:
        rep = build_report(root)
    except LifecycleError as exc:
        print("LIFECYCLE CHECK FAILED: %s" % exc)
        return 1
    rep["rows_dir"] = "rows"
    text = json.dumps(rep, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    out_path = os.path.join(root, OUT_REL)
    if a.write:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        o = rep["operational"]
        print("LIFECYCLE WRITE OK rows=%d states=%s exits=%d trigger=%s alerts=%s" % (
            o["total_rows"], json.dumps(o["state_counts"], sort_keys=True),
            o["observed_exits_from_awaiting_data"], rep["anytime_valid_ledger"]["trigger_state"],
            ",".join(rep["alerts"]) or "-"))
        return 0
    if not os.path.exists(out_path):
        print("LIFECYCLE CHECK FAILED: output missing")
        return 1
    disk = open(out_path, encoding="utf-8").read()
    if disk != text:
        print("LIFECYCLE CHECK FAILED: data/lifecycle-analysis.json is stale")
        return 1
    o = rep["operational"]
    print("LIFECYCLE CHECK OK rows=%d states=%s exits=%d trigger=%s" % (
        o["total_rows"], json.dumps(o["state_counts"], sort_keys=True),
        o["observed_exits_from_awaiting_data"], rep["anytime_valid_ledger"]["trigger_state"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
