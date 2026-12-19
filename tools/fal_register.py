#!/usr/bin/env python3
"""Register LEDGER-INTERNAL predictions as FAL rows from a batch JSON spec.

Usage:
    python tools/fal_register.py <spec.json> [--root <falsification-ledger>] [--dry-run]

Spec: {"registered_at": ISO, "source_file": "sources/...md", "rows": [
        {"statement": "...", "quote": "...", "metric": "...", "comparator": ">=",
         "target": 1, "deadline": "2027-01-31T23:59:59Z", "baseline": 0,
         "window_note": "..."} ]}

Each row gets the next FAL-#### id, a source anchor into the frozen source file
(quote must be a literal substring of one line), preregistration sentinel, and
protocol_slots.  Writes rows/FAL-####.json unless --dry-run.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys


def next_id(root, rows_dir):
    ids = []
    for p in glob.glob(os.path.join(rows_dir, 'FAL-*.json')):
        m = re.search(r'FAL-(\d+)\.json$', p)
        if m:
            ids.append(int(m.group(1)))
    return max(ids + [0]) + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    spec = json.load(open(a.spec, encoding='utf-8'))
    reg_at = spec['registered_at']
    src_rel = spec['source_file']
    src_path = os.path.join(root, src_rel)
    text = open(src_path, encoding='utf-8').read()
    lines = text.splitlines()
    src_sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
    rows_dir = os.path.join(root, 'rows')
    n = next_id(root, rows_dir)
    out_files = []
    for item in spec['rows']:
        quote = item['quote']
        line_no = next((i + 1 for i, ln in enumerate(lines) if quote in ln), None)
        if line_no is None:
            sys.exit('quote not found in source file: ' + quote)
        rid = 'FAL-%04d' % n
        n += 1
        sentinel = 'FUTURE_UNOBSERVED_AS_OF_' + reg_at
        obs = 'deadline ' + item['deadline'] + '; ' + item.get('window_note', 'ledger snapshot at deadline')
        channel = item.get('channel', 'LEDGER-INTERNAL')
        if channel == 'LEDGER-INTERNAL':
            recompute_script = 'tools/ledger_probe.py@HEAD'
            threshold_def = ('primary binary predicate: ' + item['statement']
                             + ' | five sigma is the court booking convention, not the threshold; '
                             + 'tools/ledger_probe.py computes the metric.')
            probe_extra = {'evaluator': recompute_script}
            mission = 'falsification-ledger internal audit (self-prediction over sibling ledger state)'
            data_source = ('local ledger snapshots at deadline: agent-math-ledger / '
                           'agent-physics-ledger / falsification-ledger')
            source_note = 'internal-audit self-prediction; local frozen source file'
            refutation_shape = [
                'at the deadline the metric fails the registered predicate (%s %s %s) => FALSIFIED (death certificate)'
                % (item['metric'], item['comparator'], item['target']),
                'at the deadline the metric satisfies the predicate => SURVIVED receipt, not proof of the framework',
                'source withdrawal or a deadline/window chosen after data => REVERSAL',
            ]
            history_note = ('internal ledger self-prediction; baseline metric recorded at registration: %s'
                            % (item.get('baseline'),))
        elif channel == 'external-evidence-watch':
            recompute_script = item.get('recompute_script', '')
            if not (str(recompute_script).startswith('tools/') and str(recompute_script).endswith('@HEAD')):
                sys.exit('external-evidence-watch requires recompute_script pinned as tools/<probe>.py@HEAD')
            if not item.get('evidence_package'):
                sys.exit('external-evidence-watch requires evidence_package provenance')
            threshold_def = ('primary binary predicate: ' + item['statement']
                             + ' | five sigma is the court booking convention, not the threshold; '
                             + str(recompute_script) + ' computes the metric from a verified public snapshot.')
            probe_extra = {
                'evaluator': recompute_script,
                'evidence_package': item['evidence_package'],
            }
            mission = item.get('mission', 'external evidence-pack assertion watch (public snapshot at deadline)')
            data_source = item.get('data_source', 'public external endpoint snapshot at deadline')
            source_note = 'external evidence-pack watch; frozen assertion clause; public snapshot required at deadline'
            refutation_shape = [
                'at the deadline a verified fresh snapshot fails the registered predicate (%s %s %s) => FALSIFIED (death certificate)'
                % (item['metric'], item['comparator'], item['target']),
                'at the deadline a verified fresh snapshot satisfies the predicate => SURVIVED receipt, not proof of the external claim',
                'a snapshot that fails the probe self-check, or a deadline/window chosen after data => NO CERTIFICATE / REVERSAL',
            ]
            history_note = ('external evidence-pack assertion; baseline recorded at registration: %s; package %s'
                            % (item.get('baseline'), item['evidence_package'].get('case_id', 'unknown')))
        else:
            sys.exit('unsupported channel in spec: ' + repr(channel))
        row = {
            'prophecy_id': rid,
            'prophecy_statement': item['statement'],
            'source_anchor': {
                'path': src_rel,
                'line': line_no,
                'quote': quote,
                'source_frozen_at': spec.get('source_frozen_at', reg_at),
                'pdf_equivalent_anchor': src_rel + '@local-2026-12-19:"' + quote + '"',
                'source_sha256': src_sha,
                'note': source_note,
            },
            'frozen_window': {
                'observation_window': obs,
                'deadline': item['deadline'],
                'registered_at': reg_at,
                'data_unblinding_at': sentinel,
                'data_release_status': 'AWAITING_DATA',
            },
            'threshold': {
                'sigma_threshold': 5.0,
                'definition': threshold_def,
                'recompute_script': recompute_script,
            },
            'probe': {
                'channel': channel,
                'mission': mission,
                'probe_status': 'AWAITING_DATA',
                'data_source': data_source,
                'metric': item['metric'],
                'comparator': item['comparator'],
                'target': item['target'],
                'registered_baseline': item.get('baseline'),
                **probe_extra,
            },
            'verdict_state': 'AWAITING_DATA',
            'registration_class': 'PREREGISTERED',
            'evidence_tier': 'L1',
            'post_hoc_reason': '',
            'refutation_shape': refutation_shape,
            'backend_declaration': {'python': '3.13.16', 'seed': int(spec.get('seed', 20261219))},
            'protocol_slots': {
                'threshold_recompute_receipt': False,
                'probe_watch': False,
                'external_recompute': False,
                'pdf_equivalent_anchor': True,
            },
            'history': [
                {'timestamp': reg_at, 'event': 'preregistered', 'actor': 'registrar',
                 'note': history_note},
                {'timestamp': reg_at, 'event': 'state_transition', 'from': 'PREREGISTERED',
                 'to': 'AWAITING_DATA', 'actor': 'registrar'},
            ],
        }
        fn = os.path.join(rows_dir, rid + '.json')
        if not a.dry_run:
            open(fn, 'w', encoding='utf-8').write(json.dumps(row, ensure_ascii=False, indent=2) + '\n')
        out_files.append(fn)
        print(('DRY ' if a.dry_run else 'wrote ') + fn)
    return 0


if __name__ == '__main__':
    sys.exit(main())