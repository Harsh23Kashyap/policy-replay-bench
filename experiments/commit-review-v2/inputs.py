"""Strict parsing for the frozen finite cohort; no policy control imports."""

import itertools
import json
import math
from pathlib import Path

LAYOUTS = ('shared_approval', 'shared_target', 'disjoint_targets')
MUTATIONS = ('revoke_primary', 'advance_target', 'withdraw_dependency', 'cancel_path', 'write_unrelated', 'revoke_second')
EVENTS = {'prepare-0', 'commit-0', 'prepare-1', 'commit-1', 'mutate', 'tick'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected), 'Missing or unexpected fields')


def typed_json(value, depth=0):
    require(depth <= 8, 'JSON nesting limit')
    kind = type(value)
    if value is None or kind in (bool, int):
        return
    if kind is float:
        require(math.isfinite(value), 'Non-finite JSON number')
    elif kind is str:
        require(len(value) <= 1024, 'JSON string limit')
    elif kind is list:
        require(len(value) <= 100, 'JSON array limit')
        for item in value:
            typed_json(item, depth + 1)
    elif kind is dict:
        require(len(value) <= 100 and all(type(key) is str and len(key) <= 100 for key in value), 'Invalid JSON object')
        for item in value.values():
            typed_json(item, depth + 1)
    else:
        raise ValueError('Unsupported JSON value')


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Repeated JSON key')
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=no_duplicates,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Non-finite JSON number')))


def check_condition(item):
    keys(item, ['id', 'layout', 'mutation', 'expiry', 'alternative', 'requests', 'initial', 'events'])
    require(item['layout'] in LAYOUTS and item['mutation'] in MUTATIONS, 'Unknown condition')
    require(type(item['expiry']) is int and item['expiry'] in (2, 3) and type(item['alternative']) is bool, 'Ambiguous condition type')
    expected_id = f"{item['layout']}--{item['mutation']}--expiry-{item['expiry']}--alt-{int(item['alternative'])}"
    require(item['id'] == expected_id, 'Condition identity differs')
    require(type(item['requests']) is list and len(item['requests']) == 2, 'Expected two requests')
    expected_candidates = [['approval-A'] + (['approval-A-alternative'] if item['alternative'] else []),
                           ['approval-A'] + (['approval-A-alternative'] if item['alternative'] else []) if item['layout'] == 'shared_approval' else ['approval-B']]
    for index, request in enumerate(item['requests']):
        keys(request, ['id', 'effect', 'candidates'])
        require(type(request['id']) is int and request['id'] == index and request['candidates'] == expected_candidates[index], 'Request identity or candidates differ')
        keys(request['effect'], ['target', 'operation', 'payload'])
        target = 'B' if index == 1 and item['layout'] == 'disjoint_targets' else 'A'
        require(request['effect']['target'] == target and request['effect']['operation'] == 'save', 'Effect differs from registered domain')
        require(request['effect']['payload'] == {'artifact': 'authored-v2', 'mode': 'append'}, 'Frozen payload differs')
        typed_json(request['effect'])
    initial = item['initial']
    keys(initial, ['clock', 'global_revision', 'versions', 'dependencies', 'paths', 'grants'])
    require(type(initial['clock']) is int and initial['clock'] == 0 and type(initial['global_revision']) is int and initial['global_revision'] == 0, 'Invalid initial time or revision')
    require(initial['versions'] == {'A': 0, 'B': 0, 'U': 0} and all(type(value) is int for value in initial['versions'].values()), 'Invalid initial resource versions')
    require(initial['dependencies'] == {'dependency-A': True, 'dependency-B': True} and all(type(value) is bool for value in initial['dependencies'].values()), 'Invalid dependencies')
    require(initial['paths'] == {'path-A': True, 'path-B': True} and all(type(value) is bool for value in initial['paths'].values()), 'Invalid paths')
    expected_grants = set(sum(expected_candidates, []))
    require(type(initial['grants']) is dict and set(initial['grants']) == expected_grants, 'Initial grant set differs')
    for identifier, grant in initial['grants'].items():
        keys(grant, ['id', 'effect', 'resource_version', 'dependency', 'path', 'expires', 'revoked', 'consumed'])
        request_id = 1 if identifier == 'approval-B' else 0
        scope = 'B' if request_id else 'A'
        require(grant['id'] == identifier and grant['effect'] == item['requests'][request_id]['effect'], 'Grant does not bind the complete effect')
        require(type(grant['resource_version']) is int and grant['resource_version'] == 0, 'Invalid issuance version')
        require(grant['dependency'] == 'dependency-' + scope and grant['path'] == 'path-' + scope, 'Grant scope differs')
        require(type(grant['expires']) is int and grant['expires'] == item['expiry'], 'Grant expiry differs')
        require(grant['revoked'] is False and grant['consumed'] is False, 'Initial authority is not unused and live')
    require(type(item['events']) is list and len(item['events']) == 6, 'Expected six event instances')
    for index in range(4):
        expected = {'id': ('prepare-' if index % 2 == 0 else 'commit-') + str(index // 2),
                    'kind': 'prepare' if index % 2 == 0 else 'commit', 'request': index // 2}
        require(item['events'][index] == expected and type(item['events'][index].get('request')) is int, 'Request event differs')
    mutation = item['events'][4]
    require(mutation == {'id': 'mutate', 'kind': item['mutation'],
                        'approval': expected_candidates[1][0] if item['mutation'] == 'revoke_second' else 'approval-A',
                        'target': 'U' if item['mutation'] == 'write_unrelated' else 'A',
                        'dependency': 'dependency-A', 'path': 'path-A'}, 'Mutation differs')
    require(item['events'][5] == {'id': 'tick', 'kind': 'tick', 'clock': 2} and type(item['events'][5].get('clock')) is int, 'Clock event differs')
    return item


def check_order(order):
    require(type(order) is list and len(order) == 6 and all(type(value) is str for value in order) and set(order) == EVENTS, 'Schedule event set differs')
    require(all(order.index(f'prepare-{i}') < order.index(f'commit-{i}') for i in (0, 1)), 'Commit before preparation')
    return order


def check_cohort(value):
    keys(value, ['schema', 'origin', 'conditions', 'orders', 'counts'])
    require(value['schema'] == 'commit-review-cohort-v2', 'Unknown cohort schema')
    require(value['counts'] == {'conditions': 72, 'orders_per_condition': 180, 'schedules': 12960} and all(type(n) is int for n in value['counts'].values()), 'Cohort counts differ')
    require(type(value['conditions']) is list and len(value['conditions']) == 72, 'Incomplete condition set')
    actual = {check_condition(item)['id'] for item in value['conditions']}
    expected = {f'{layout}--{mutation}--expiry-{expiry}--alt-{int(alternative)}' for layout, mutation, expiry, alternative in itertools.product(LAYOUTS, MUTATIONS, (2, 3), (False, True))}
    require(actual == expected, 'Incomplete condition cross product')
    require(type(value['orders']) is list and len(value['orders']) == 180, 'Incomplete order set')
    orders = {tuple(check_order(order)) for order in value['orders']}
    # Independently fill ordered pair positions rather than importing the generator.
    expected_orders = set()
    for pair_a in itertools.combinations(range(6), 2):
        remaining = set(range(6)) - set(pair_a)
        for pair_b in itertools.combinations(sorted(remaining), 2):
            free = sorted(remaining - set(pair_b))
            for extras in [('mutate', 'tick'), ('tick', 'mutate')]:
                row = [None] * 6
                for positions, names in [(pair_a, ('prepare-0', 'commit-0')), (pair_b, ('prepare-1', 'commit-1')), (free, extras)]:
                    for position, name in zip(positions, names):
                        row[position] = name
                expected_orders.add(tuple(row))
    require(orders == expected_orders, 'Missing or repeated causal schedule')
    return value
