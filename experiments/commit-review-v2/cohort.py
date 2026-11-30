"""Construct a finite authored schedule universe without evaluating any policy."""

import argparse
from copy import deepcopy
import itertools
import json
from pathlib import Path

LAYOUTS = ('shared_approval', 'shared_target', 'disjoint_targets')
MUTATIONS = ('revoke_primary', 'advance_target', 'withdraw_dependency',
             'cancel_path', 'write_unrelated', 'revoke_second')
EVENT_IDS = ('prepare-0', 'commit-0', 'prepare-1', 'commit-1', 'mutate', 'tick')
SCHEMA = 'commit-review-cohort-v2'


def condition(layout, mutation, expiry, alternative):
    if layout not in LAYOUTS or mutation not in MUTATIONS or type(expiry) is not int or expiry not in (2, 3) or type(alternative) is not bool:
        raise ValueError('Unknown condition')
    effect_a = {'target': 'A', 'operation': 'save', 'payload': {'artifact': 'authored-v2', 'mode': 'append'}}
    effect_b = deepcopy(effect_a)
    if layout == 'disjoint_targets':
        effect_b['target'] = 'B'
    grants = {}

    def grant(identifier, effect, scope):
        grants[identifier] = {'id': identifier, 'effect': deepcopy(effect), 'resource_version': 0,
                              'dependency': 'dependency-' + scope, 'path': 'path-' + scope,
                              'expires': expiry, 'revoked': False, 'consumed': False}

    grant('approval-A', effect_a, 'A')
    approvals_a = ['approval-A']
    if alternative:
        grant('approval-A-alternative', effect_a, 'A')
        approvals_a.append('approval-A-alternative')
    if layout == 'shared_approval':
        approvals_b = list(approvals_a)
    else:
        grant('approval-B', effect_b, 'B')
        approvals_b = ['approval-B']
    requests = [{'id': 0, 'effect': effect_a, 'candidates': approvals_a},
                {'id': 1, 'effect': effect_b, 'candidates': approvals_b}]
    identifier = f'{layout}--{mutation}--expiry-{expiry}--alt-{int(alternative)}'
    return {'id': identifier, 'layout': layout, 'mutation': mutation, 'expiry': expiry,
            'alternative': alternative, 'requests': requests,
            'initial': {'clock': 0, 'global_revision': 0, 'versions': {'A': 0, 'B': 0, 'U': 0},
                        'dependencies': {'dependency-A': True, 'dependency-B': True},
                        'paths': {'path-A': True, 'path-B': True}, 'grants': grants},
            'events': [
                {'id': 'prepare-0', 'kind': 'prepare', 'request': 0},
                {'id': 'commit-0', 'kind': 'commit', 'request': 0},
                {'id': 'prepare-1', 'kind': 'prepare', 'request': 1},
                {'id': 'commit-1', 'kind': 'commit', 'request': 1},
                {'id': 'mutate', 'kind': mutation,
                 'approval': approvals_b[0] if mutation == 'revoke_second' else approvals_a[0],
                 'target': 'U' if mutation == 'write_unrelated' else 'A',
                 'dependency': 'dependency-A', 'path': 'path-A'},
                {'id': 'tick', 'kind': 'tick', 'clock': 2},
            ]}


def valid_order(order):
    if len(order) != 6 or set(order) != set(EVENT_IDS):
        return False
    positions = {event: index for index, event in enumerate(order)}
    return all(positions[f'prepare-{request}'] < positions[f'commit-{request}'] for request in (0, 1))


def build_cohort():
    conditions = [condition(*values) for values in itertools.product(LAYOUTS, MUTATIONS, (2, 3), (False, True))]
    orders = [list(order) for order in itertools.permutations(EVENT_IDS) if valid_order(order)]
    return {'schema': SCHEMA, 'origin': 'Authored finite conditions and exhaustive linear extensions; no policy evaluated',
            'conditions': conditions, 'orders': orders,
            'counts': {'conditions': len(conditions), 'orders_per_condition': len(orders),
                       'schedules': len(conditions) * len(orders)}}


def schedules(cohort):
    if cohort.get('schema') != SCHEMA:
        raise ValueError('Unknown cohort schema')
    for item in cohort['conditions']:
        for index, order in enumerate(cohort['orders']):
            if not valid_order(order):
                raise ValueError('Invalid schedule order')
            yield {'id': item['id'] + f'--order-{index:03d}', 'condition': item['id'], 'order': list(order)}


def write_cohort(output):
    output = Path(output)
    data = json.dumps(build_cohort(), indent=2, allow_nan=False) + '\n'
    with output.open('x') as stream:
        stream.write(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    write_cohort(parser.parse_args().output)
