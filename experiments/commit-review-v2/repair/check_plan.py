"""Exhaustive permutation oracle for a fixed-prefix counterfactual continuation.

This checker imports neither the planner nor policy-control implementation.
"""

import itertools
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from inputs import check_condition, check_order, keys, require
from reference import judge, resolve, same_json

ARMS = ('direct_atomic', 'certificate_atomic', 'preflight_only', 'global_revision')


def reference_trace(condition, order, prefix_length, history_arm):
    events = {event['id']: event for event in condition['events']}
    prefix, effects, prepared, records = [], [], {}, []
    invalid_history, target_effects = False, set()
    for index, identifier in enumerate(order):
        event = events[identifier]
        kind = event['kind']
        before = resolve(condition, prefix, effects)
        record = {'index': index, 'event': identifier, 'kind': kind, 'before': before}
        arm = history_arm if index < prefix_length else 'direct_atomic'
        if kind in ('prepare', 'commit'):
            decision = judge(condition, prefix, effects, event['request'])
            chosen = decision['approval']
            if kind == 'prepare':
                prepared[event['request']] = {'approval': chosen, 'revision': before['global_revision']}
                record.update(status='prepared', approval=chosen)
            else:
                require(event['request'] in prepared, 'Reference continuation lacks preparation')
                if arm == 'preflight_only':
                    chosen = prepared[event['request']]['approval']
                elif arm == 'global_revision' and prepared[event['request']]['revision'] != before['global_revision']:
                    chosen = None
                record.update(status='withheld' if chosen is None else 'applied', approval=chosen)
                if chosen is not None:
                    authorized = any(row['approval'] == chosen and not row['reasons'] for row in decision['candidates'])
                    if index < prefix_length and not authorized:
                        invalid_history = True
                    if index >= prefix_length:
                        require(authorized, 'Reference atomic continuation applied an unauthorized effect')
                        target_effects.add(event['request'])
                    effects.append({'index': index, 'request': event['request'], 'approval': chosen})
        else:
            record['status'] = 'external_change'
        prefix.append(event)
        record['after'] = resolve(condition, prefix, effects)
        records.append(record)
    return records, invalid_history, target_effects


def inversion_cost(original, proposed):
    rank = {name: index for index, name in enumerate(original)}
    return sum(rank[proposed[left]] > rank[proposed[right]]
               for left in range(len(proposed)) for right in range(left + 1, len(proposed)))


def check_plan(condition, result):
    check_condition(condition)
    keys(result, ['schema', 'query', 'status', 'cost', 'suffix', 'checked_orders', 'history_records', 'continuation', 'final'])
    require(result['schema'] == 'commit-review-repair-v2', 'Unknown repair schema')
    query = result['query']
    keys(query, ['condition', 'order', 'prefix_length', 'target_request', 'history_arm'])
    require(query['condition'] == condition['id'], 'Repair condition differs')
    check_order(query['order'])
    length, target, arm = query['prefix_length'], query['target_request'], query['history_arm']
    require(type(length) is int and 0 <= length <= 6, 'Invalid prefix length')
    require(type(target) is int and target in (0, 1) and arm in ARMS, 'Invalid repair target or history')
    prefix, remaining = query['order'][:length], query['order'][length:]
    initial_records, unsafe, _ = reference_trace(condition, query['order'], length, arm)
    expected_history = initial_records[:length]
    require(same_json(result['history_records'], expected_history), 'Fixed history was altered')
    current = expected_history[-1]['after'] if length else resolve(condition, [], [])
    expected_status, best = 'no_repair', None
    inspected = []
    if unsafe:
        expected_status = 'invalid_history'
    elif f'commit-{target}' in prefix:
        expected_status = 'target_not_pending'
    else:
        for suffix in itertools.permutations(remaining):
            order = prefix + list(suffix)
            if any(order.index(f'prepare-{i}') > order.index(f'commit-{i}') for i in (0, 1)):
                continue
            records, _, completed = reference_trace(condition, order, length, arm)
            cost = inversion_cost(remaining, suffix)
            inspected.append(cost)
            if target in completed:
                candidate = (cost, suffix, records)
                if best is None or candidate[:2] < best[:2]:
                    best = candidate
        if best is not None:
            expected_status = 'repair_found'
    require(result['status'] == expected_status, 'Repair feasibility differs from exhaustive oracle')
    expected_cost = None if best is None else best[0]
    require(same_json(result['cost'], expected_cost), 'Repair cost is not the bounded minimum')
    expected_count = len(inspected) if best is None else sum(cost <= best[0] for cost in inspected)
    require(type(result['checked_orders']) is int and result['checked_orders'] == expected_count, 'Search-count receipt differs')
    if best is None:
        require(result['suffix'] is None and result['continuation'] == [] and same_json(result['final'], current), 'No-repair result fabricated a continuation')
    else:
        require(result['suffix'] == list(best[1]), 'Repair does not use the declared lexical tie break')
        require(same_json(result['continuation'], best[2][length:]), 'Repair transition evidence differs')
        require(same_json(result['final'], best[2][-1]['after']), 'Repair final state differs')
    return {'verified': True, 'status': expected_status, 'minimum_adjacent_swaps': expected_cost,
            'suffix_orders_enumerated': len(inspected), 'prefix_events_preserved': length}
