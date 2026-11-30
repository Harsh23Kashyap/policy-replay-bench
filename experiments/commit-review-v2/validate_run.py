"""Independently verify every recorded transition and exact cohort coverage."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from analysis import ARMS, add, empty_summary
from check_replay import check_replay
from inputs import check_cohort, keys, no_duplicates, read_json, require
from reference import same_json

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(run):
    reg = read_json(ROOT / 'registration.json')
    require(reg['status'] == 'frozen_before_scoring', 'Missing frozen registration')
    required = {'PROTOCOL.md', 'cohort.json', 'cohort.py', 'reference.py', 'controls.py', 'inputs.py',
                'check_replay.py', 'run_study.py', 'validate_run.py', 'analysis.py', 'original-seals.json'}
    require(required <= set(reg['files']), 'Registration omits a required source')
    for name, expected in reg['files'].items():
        target = ROOT / name
        require(target.resolve().is_relative_to(ROOT) and sha(target) == expected, 'Registered file changed: ' + name)
    seals = read_json(ROOT / 'original-seals.json')
    for name, expected in seals['files'].items():
        require(sha(PROJECT / name) == expected, 'Original baseline changed: ' + name)
    cohort = check_cohort(read_json(ROOT / 'cohort.json'))
    receipt = read_json(run / 'run-receipt.json')
    require(receipt['schema'] == 'commit-review-run-v2' and receipt['complete'] is True, 'Incomplete execution receipt')
    require(receipt['registered_sha256'] == sha(ROOT / 'registration.json') and receipt['cohort_sha256'] == sha(ROOT / 'cohort.json'), 'Execution input binding differs')
    require(receipt['original_files_unchanged'] == len(seals['files']) == 42, 'Original seal count differs')
    require(receipt['limits'] == {'seconds': 120, 'bytes': 268435456}, 'Execution limit changed')
    require(type(receipt['elapsed_seconds']) in (int, float) and math.isfinite(receipt['elapsed_seconds']) and 0 <= receipt['elapsed_seconds'] <= 120, 'Invalid execution duration')
    records = run / 'records.jsonl'
    require(records.stat().st_size == receipt['output_bytes'] <= 268435456 and sha(records) == receipt['records_sha256'], 'Execution output binding differs')
    require(type(receipt['schedules_recorded']) is int and receipt['schedules_recorded'] == 12960, 'Recorded cohort incomplete')
    summary = empty_summary()
    with records.open() as stream:
        for condition in cohort['conditions']:
            for index, order in enumerate(cohort['orders']):
                line = stream.readline(1024 * 1024)
                require(line.endswith('\n'), 'Missing, truncated or oversized schedule receipt')
                row = json.loads(line, object_pairs_hook=no_duplicates,
                                 parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Non-finite record')))
                keys(row, ['id', 'condition', 'order', 'arms'])
                expected_id = condition['id'] + f'--order-{index:03d}'
                require(row['id'] == expected_id and row['condition'] == condition['id'] and row['order'] == order, 'Schedule omitted, reordered or altered')
                keys(row['arms'], ARMS)
                checks = {}
                for arm in ARMS:
                    require(row['arms'][arm]['arm'] == arm, 'Control arm identity differs')
                    checks[arm] = check_replay(condition, order, row['arms'][arm])
                direct = {key: value for key, value in row['arms']['direct_atomic'].items() if key != 'arm'}
                certificate = {key: value for key, value in row['arms']['certificate_atomic'].items() if key != 'arm'}
                add(summary, condition['id'], checks, same_json(direct, certificate), expected_id)
        require(stream.read(1) == '', 'Unexpected additional schedule receipts')
    require(summary['schedules'] == 12960 and len(summary['conditions']) == 72, 'Validation coverage incomplete')
    return {'schema': 'commit-review-validation-v2', 'recording_complete': True,
            'original_files_unchanged': 42, 'registration_sha256': sha(ROOT / 'registration.json'),
            'cohort_sha256': sha(ROOT / 'cohort.json'), 'records_sha256': sha(records),
            'run_receipt_sha256': sha(run / 'run-receipt.json'), 'analysis': summary,
            'all_controls_follow_spec': all(summary['arms'][arm]['policy_mismatches'] == 0 for arm in ARMS),
            'primary_target_met': summary['atomic_replays_different'] == 0 and all(summary['arms'][arm]['policy_mismatches'] == 0 and summary['arms'][arm]['unauthorized_commits'] == 0 for arm in ('direct_atomic', 'certificate_atomic'))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.run)
    with args.output.open('x') as output:
        output.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'recording_complete': result['recording_complete'], 'primary_target_met': result['primary_target_met'], 'schedules': result['analysis']['schedules']}))
