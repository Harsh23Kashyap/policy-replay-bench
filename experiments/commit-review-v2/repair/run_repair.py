"""First registered planner execution; outputs never replace an earlier run."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent
PRIMARY = ROOT.parent
sys.path.insert(0, str(PRIMARY))
from inputs import read_json, require
from planner import plan


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bindings():
    registration = read_json(ROOT / 'registration.json')
    require(registration['status'] == 'frozen_before_planner_evaluation', 'Planner registration required')
    require(registration['primary_registration_sha256'] == sha(PRIMARY / 'registration.json'), 'Primary registration changed')
    for name, expected in read_json(PRIMARY / 'registration.json')['files'].items():
        require(sha(PRIMARY / name) == expected, 'Primary registered input changed: ' + name)
    for name, expected in registration['files'].items():
        target = ROOT / name
        require(target.resolve().is_relative_to(ROOT) and sha(target) == expected, 'Repair registered input changed: ' + name)
    seals = read_json(PRIMARY / 'original-seals.json')
    project = PRIMARY.parents[1]
    for name, expected in seals['files'].items():
        require(sha(project / name) == expected, 'Original baseline changed: ' + name)
    return sha(ROOT / 'registration.json')


def run(output):
    registered = bindings()
    fixtures = read_json(PRIMARY / 'repair-fixtures.json')['fixtures'] + read_json(ROOT / 'supplementary-fixtures.json')['fixtures']
    conditions = {item['id']: item for item in read_json(PRIMARY / 'cohort.json')['conditions']}
    require(not output.exists(), 'Repair run already exists')
    output.mkdir(parents=True)
    started = time.monotonic()
    receipt = {'schema':'commit-review-repair-run-v2','complete':False,'registration_sha256':registered,
               'started_utc':datetime.now(timezone.utc).isoformat(),'limits':{'seconds':15,'bytes':67108864}}
    rows = []
    try:
        for fixture in fixtures:
            require(time.monotonic()-started <= 15, 'Planner time limit')
            result = plan(conditions[fixture['condition']], fixture['order'], fixture['prefix_length'], fixture['target_request'], fixture['history_arm'])
            rows.append({'fixture':fixture['id'],'result':result})
        data = (json.dumps(rows,indent=2,allow_nan=False)+'\n').encode()
        require(len(data) <= 67108864 and time.monotonic()-started <= 15,'Planner resource limit')
        (output/'plans.json').write_bytes(data)
        receipt.update(complete=True,fixtures_recorded=len(rows),plans_sha256=hashlib.sha256(data).hexdigest(),output_bytes=len(data))
    except BaseException as error:
        receipt['failure']=type(error).__name__+': '+str(error)
        (output/'partial-plans.json').write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
        raise
    finally:
        receipt.update(finished_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.monotonic()-started)
        (output/'run-receipt.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'complete':True,'fixtures':len(rows),'elapsed_seconds':receipt['elapsed_seconds']}))


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args().output)
