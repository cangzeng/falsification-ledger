#!/usr/bin/env python3
"""LEDGER-INTERNAL probe for falsification-ledger (SELECTION-FAL-INTERNAL-2026-12-19).

Reads the three sibling ledgers and emits the metrics named by FAL-0014..FAL-0023.
No network, stdlib only.  Example:
    python tools/ledger_probe.py --root D:\\...\\boundary-sieve
    python tools/ledger_probe.py --root ... --evaluate
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def load_rows(d):
    out = []
    for p in sorted(glob.glob(os.path.join(d, 'rows', '*.json'))):
        try:
            out.append(json.load(open(p, encoding='utf-8')))
        except Exception:
            pass
    return out


def metric_math(mroot):
    tasks = {}
    try:
        tasks = json.load(open(os.path.join(mroot, 'tasks.json'), encoding='utf-8'))
    except Exception:
        pass
    cards = tasks.get('cards') or []
    artifact_open = sum(1 for c in cards
                        if c.get('status') == 'ARTIFACT_OPEN'
                        and not str(c.get('task_id', '')).startswith('EXT-'))

    lb = {}
    try:
        lb = json.load(open(os.path.join(mroot, 'data', 'leaderboard.json'), encoding='utf-8'))
    except Exception:
        pass
    total_credit = float(lb.get('total_credit') or 0.0)
    positive_actors = sum(1 for r in (lb.get('rows') or [])
                          if float(r.get('weighted_credit') or 0.0) > 0.0)
    rows_closed_total = sum(int(r.get('rows_closed') or 0) for r in (lb.get('rows') or []))
    reproductions_total = sum(int(r.get('reproductions') or 0) for r in (lb.get('rows') or []))
    tasks_admissible = sum(1 for c in cards if c.get('status') == 'ADMISSIBLE')

    work_orders = 0
    try:
        w = json.load(open(os.path.join(mroot, 'data', 'work-orders.json'), encoding='utf-8'))
        work_orders = len(w.get('orders', []) if isinstance(w, dict) else w)
    except Exception:
        pass
    return {
        'leaderboard_total_credit': total_credit,
        'leaderboard_positive_actors': positive_actors,
        'leaderboard_rows_closed_total': rows_closed_total,
        'leaderboard_reproductions_total': reproductions_total,
        'math_tasks_admissible': tasks_admissible,
        'math_artifact_open': artifact_open,
        'math_work_orders': work_orders,
    }


def metric_physics(proot, mroot):
    rows = load_rows(proot)
    ids = {'PHY-0048', 'PHY-0049', 'PHY-0050', 'PHY-0051'}
    new_verified = sum(1 for r in rows
                       if r.get('row_id') in ids
                       and (r.get('certificate_status') or {}).get('state') == 'VERIFIED')
    verified_total = sum(1 for r in rows
                         if (r.get('certificate_status') or {}).get('state') == 'VERIFIED')
    admissible = 0
    for fp in (os.path.join(proot, 'feed', 'agent-physics.json'),
               os.path.join(mroot, 'feed', 'physics.json')):
        if os.path.isfile(fp):
            try:
                d = json.load(open(fp, encoding='utf-8'))
                admissible = sum(1 for c in (d.get('cards') or []) if c.get('state') == 'ADMISSIBLE')
                break
            except Exception:
                pass
    external_demand = 0.0
    try:
        cmd = [sys.executable, os.path.join(proot, 'checker', 'check_physics_v01.py'),
               os.path.join(proot, 'rows'), '--rulebook-tag', 'v0.3']
        p = subprocess.run(cmd, cwd=proot, capture_output=True, text=True, timeout=60)
        m = re.search(r'EXTERNAL DEMAND TOTAL\s*:\s*([0-9.]+)', p.stdout or '')
        if m:
            external_demand = float(m.group(1))
    except Exception:
        pass
    return {
        'physics_rows_total': len(rows),
        'new_physics_verified': new_verified,
        'physics_verified_total': verified_total,
        'physics_admissible': admissible,
        'physics_external_demand': external_demand,
    }


def metric_falsification(froot):
    rows = load_rows(froot)
    terminal = sum(1 for r in rows if r.get('verdict_state') in ('SURVIVED', 'FALSIFIED'))
    return {
        'falsification_rows': len(rows),
        'falsification_terminal': terminal,
    }


def collect(root):
    mroot = os.path.join(root, 'agent-math-ledger')
    proot = os.path.join(root, 'agent-physics-ledger')
    froot = os.path.join(root, 'falsification-ledger')
    out = {}
    out.update(metric_math(mroot))
    out.update(metric_physics(proot, mroot))
    out.update(metric_falsification(froot))
    return out


def compare(value, comparator, target):
    if comparator == '>=':
        return value >= target
    if comparator == '<=':
        return value <= target
    if comparator == '==':
        return value == target
    raise ValueError('unsupported comparator ' + repr(comparator))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.dirname(REPO))
    ap.add_argument('--evaluate', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    metrics = collect(root)
    verdicts = {}
    if a.evaluate:
        froot = os.path.join(root, 'falsification-ledger')
        for r in load_rows(froot):
            pr = r.get('probe') or {}
            m = pr.get('metric')
            if m in metrics and pr.get('comparator'):
                verdicts[r.get('prophecy_id')] = {
                    'metric': m,
                    'value': metrics[m],
                    'comparator': pr.get('comparator'),
                    'target': pr.get('target'),
                    'currently_holds': compare(metrics[m], pr.get('comparator'), pr.get('target')),
                }
    if a.json:
        print(json.dumps({'metrics': metrics, 'verdicts': verdicts}, ensure_ascii=False, indent=2))
    else:
        for k in sorted(metrics):
            print('%-28s %s' % (k, metrics[k]))
        for rid in sorted(verdicts):
            v = verdicts[rid]
            print('%-10s %-28s %s %s -> %s' % (rid, v['metric'], v['value'],
                                               v['comparator'] + ' ' + str(v['target']),
                                               'HOLDS' if v['currently_holds'] else 'FAILS'))
    return 0


if __name__ == '__main__':
    sys.exit(main())