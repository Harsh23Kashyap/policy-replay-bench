"""Validate all registered repair fixtures with a separate permutation oracle."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
PRIMARY=ROOT.parent
sys.path.insert(0,str(PRIMARY))
from inputs import read_json,require,keys
from check_plan import check_plan


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(run):
    registration=read_json(ROOT/'registration.json')
    require(registration['status']=='frozen_before_planner_evaluation','Missing frozen repair registration')
    require(registration['primary_registration_sha256']==sha(PRIMARY/'registration.json'),'Primary binding changed')
    for name,expected in read_json(PRIMARY/'registration.json')['files'].items():
        require(sha(PRIMARY/name)==expected,'Changed primary source: '+name)
    for name,expected in registration['files'].items():
        path=ROOT/name
        require(path.resolve().is_relative_to(ROOT) and sha(path)==expected,'Changed repair source: '+name)
    seals=read_json(PRIMARY/'original-seals.json')
    for name,expected in seals['files'].items():
        require(sha(PRIMARY.parents[1]/name)==expected,'Changed original baseline: '+name)
    receipt=read_json(run/'run-receipt.json')
    require(receipt['schema']=='commit-review-repair-run-v2' and receipt['complete'] is True,'Incomplete planner execution')
    require(receipt['registration_sha256']==sha(ROOT/'registration.json'),'Planner registration differs')
    require(receipt['limits']=={'seconds':15,'bytes':67108864},'Planner resource limit changed')
    require(type(receipt['elapsed_seconds'])in(int,float) and math.isfinite(receipt['elapsed_seconds'])and 0<=receipt['elapsed_seconds']<=15,'Invalid planner duration')
    plans=run/'plans.json'
    require(plans.stat().st_size==receipt['output_bytes']<=67108864 and sha(plans)==receipt['plans_sha256'],'Planner output binding differs')
    fixtures=read_json(PRIMARY/'repair-fixtures.json')['fixtures']+read_json(ROOT/'supplementary-fixtures.json')['fixtures']
    rows=read_json(plans)
    require(type(rows)is list and len(rows)==len(fixtures)==receipt['fixtures_recorded']==11,'Planner cohort incomplete')
    conditions={item['id']:item for item in read_json(PRIMARY/'cohort.json')['conditions']}
    checked=[]
    for fixture,row in zip(fixtures,rows):
        keys(row,['fixture','result']);require(row['fixture']==fixture['id'],'Fixture reordered or omitted')
        expected_query={key:fixture[key]for key in ['condition','order','prefix_length','target_request','history_arm']}
        require(row['result']['query']==expected_query,'Planner changed the authored query')
        independent=check_plan(conditions[fixture['condition']],row['result'])
        possible=independent['status']=='repair_found'
        require(possible==fixture['expected_possible'],'Planner outcome differs from authored expectation: '+fixture['id'])
        if 'expected_cost'in fixture:
            require(independent['minimum_adjacent_swaps']==fixture['expected_cost'],'Authored minimum cost differs')
        checked.append({'fixture':fixture['id'],**independent})
    return {'schema':'commit-review-repair-validation-v2','recording_complete':True,'fixtures_checked':11,
            'planner_registration_sha256':sha(ROOT/'registration.json'),'plans_sha256':sha(plans),
            'run_receipt_sha256':sha(run/'run-receipt.json'),'original_baseline_files_unchanged':len(seals['files']),
            'checks':checked,'scope':'Fixed authored fixtures only; minimum is within the declared fixed-prefix suffix-permutation space'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--run',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    result=validate(args.run)
    with args.output.open('x')as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'recording_complete':True,'fixtures_checked':result['fixtures_checked']}))
