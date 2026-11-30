"""Execute the registered finite simulation once into a new, bounded receipt set."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import time

from cohort import schedules
from controls import ARMS, replay
from inputs import check_cohort, read_json, require

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
LIMIT_SECONDS = 120
LIMIT_BYTES = 256 * 1024 * 1024


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registration():
    path = ROOT / 'registration.json'
    record = read_json(path)
    require(record['status'] == 'frozen_before_scoring', 'A frozen registration is required')
    required = {'PROTOCOL.md', 'cohort.json', 'cohort.py', 'reference.py', 'controls.py', 'inputs.py',
                'check_replay.py', 'run_study.py', 'validate_run.py', 'analysis.py', 'original-seals.json'}
    require(required <= set(record['files']), 'Registration omits a required input')
    for name, expected in record['files'].items():
        target = ROOT / name
        require(target.resolve().is_relative_to(ROOT), 'Registration path escapes experiment')
        require(sha(target) == expected, 'Registered file changed: ' + name)
    return sha(path)


def check_originals():
    seals = read_json(ROOT / 'original-seals.json')
    for name, expected in seals['files'].items():
        require(sha(PROJECT / name) == expected, 'Original baseline file changed: ' + name)
    return len(seals['files'])


def run(output):
    registration_sha = registration()
    original_count = check_originals()
    cohort = check_cohort(read_json(ROOT / 'cohort.json'))
    output = output.resolve()
    require(not output.exists(), 'Run directory already exists')
    output.mkdir(parents=True)
    started = time.monotonic()
    rows, size = 0, 0
    digest = hashlib.sha256()
    receipt = {'schema': 'commit-review-run-v2', 'complete': False,
               'registered_sha256': registration_sha, 'cohort_sha256': sha(ROOT / 'cohort.json'),
               'original_files_unchanged': original_count, 'started_utc': datetime.now(timezone.utc).isoformat(),
               'limits': {'seconds': LIMIT_SECONDS, 'bytes': LIMIT_BYTES},
               'environment': {'python': platform.python_version(), 'platform': platform.platform()},
               'scope': 'Deterministic local simulation; no model, network, shell action or real effect'}
    conditions = {item['id']: item for item in cohort['conditions']}
    try:
        with (output / 'records.jsonl').open('xb') as stream:
            for schedule in schedules(cohort):
                require(time.monotonic() - started <= LIMIT_SECONDS, 'Registered execution time limit')
                item = conditions[schedule['condition']]
                row = {**schedule, 'arms': {arm: replay(item, schedule['order'], arm) for arm in ARMS}}
                data = (json.dumps(row, separators=(',', ':'), allow_nan=False) + '\n').encode()
                require(size + len(data) <= LIMIT_BYTES, 'Registered output size limit')
                stream.write(data); digest.update(data)
                rows += 1; size += len(data)
        require(rows == 12960, 'Cohort execution incomplete')
        require(time.monotonic() - started <= LIMIT_SECONDS, 'Registered execution time limit')
        receipt['complete'] = True
    except BaseException as error:
        receipt['failure'] = type(error).__name__ + ': ' + str(error)
        raise
    finally:
        receipt.update(finished_utc=datetime.now(timezone.utc).isoformat(), elapsed_seconds=time.monotonic() - started,
                       schedules_recorded=rows, output_bytes=size, records_sha256=digest.hexdigest())
        (output / 'run-receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n')
    print(json.dumps({key: receipt[key] for key in ['complete', 'schedules_recorded', 'output_bytes', 'elapsed_seconds']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
