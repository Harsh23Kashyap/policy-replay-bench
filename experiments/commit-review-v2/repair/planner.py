"""Breadth-first suffix reordering for a simulated, fixed-prefix review task."""

from collections import deque
from copy import deepcopy
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from controls import ARMS, direct_select, replay, snapshot
from inputs import check_condition, check_order, require


def mutable_world(condition, recorded):
    world = deepcopy(condition['initial'])
    for key in ('clock', 'versions', 'dependencies', 'paths', 'global_revision'):
        world[key] = deepcopy(recorded[key])
    for identifier, grant in world['grants'].items():
        grant['revoked'] = identifier in recorded['revoked']
        grant['consumed'] = identifier in recorded['consumed']
    return world


def causal(order):
    return all(order.index(f'prepare-{i}') < order.index(f'commit-{i}') for i in (0, 1))


def continue_atomic(condition, prefix, suffix, world):
    world = deepcopy(world)
    events = {event['id']: event for event in condition['events']}
    requests = {request['id']: request for request in condition['requests']}
    prepared = {events[name]['request'] for name in prefix if events[name]['kind'] == 'prepare'}
    records, completed = [], set()
    for index, name in enumerate(suffix, len(prefix)):
        event = events[name]
        kind = event['kind']
        record = {'index': index, 'event': name, 'kind': kind, 'before': snapshot(world)}
        if kind == 'prepare':
            prepared.add(event['request'])
            record.update(status='prepared', approval=direct_select(world, requests[event['request']]))
        elif kind == 'commit':
            require(event['request'] in prepared, 'Continuation commits before preparation')
            request = requests[event['request']]
            approval = direct_select(world, request)
            record.update(status='withheld' if approval is None else 'applied', approval=approval)
            if approval is not None:
                world['grants'][approval]['consumed'] = True
                world['versions'][request['effect']['target']] += 1
                world['global_revision'] += 1
                completed.add(request['id'])
        else:
            if kind in ('revoke_primary', 'revoke_second'):
                world['grants'][event['approval']]['revoked'] = True
            elif kind in ('advance_target', 'write_unrelated'):
                world['versions'][event['target']] += 1
            elif kind == 'withdraw_dependency':
                world['dependencies'][event['dependency']] = False
            elif kind == 'cancel_path':
                world['paths'][event['path']] = False
            elif kind == 'tick':
                require(event['clock'] >= world['clock'], 'Clock moved backwards')
                world['clock'] = event['clock']
            else:
                raise ValueError('Unknown continuation event')
            world['global_revision'] += 1
            record['status'] = 'external_change'
        record['after'] = snapshot(world)
        records.append(record)
    return records, completed, snapshot(world)


def plan(condition, order, prefix_length, target_request, history_arm='direct_atomic'):
    check_condition(condition); check_order(order)
    require(type(prefix_length) is int and 0 <= prefix_length <= 6, 'Invalid fixed prefix')
    require(type(target_request) is int and target_request in (0, 1), 'Invalid target request')
    require(history_arm in ARMS, 'Unknown history policy')
    history = replay(condition, order, history_arm)['records'][:prefix_length]
    current = history[-1]['after'] if history else snapshot(condition['initial'])
    world = mutable_world(condition, current)
    prefix, start = tuple(order[:prefix_length]), tuple(order[prefix_length:])
    result = {'schema': 'commit-review-repair-v2',
              'query': {'condition': condition['id'], 'order': list(order), 'prefix_length': prefix_length,
                        'target_request': target_request, 'history_arm': history_arm},
              'status': 'no_repair', 'cost': None, 'suffix': None, 'checked_orders': 0,
              'history_records': history, 'continuation': [], 'final': current}
    requests = {request['id']: request for request in condition['requests']}
    events = {event['id']: event for event in condition['events']}
    for record in history:
        if record['kind'] == 'commit' and record['status'] == 'applied':
            before = mutable_world(condition, record['before'])
            if direct_select(before, requests[events[record['event']]['request']]) != record['approval']:
                result['status'] = 'invalid_history'
                return result
    if f'commit-{target_request}' in prefix:
        result['status'] = 'target_not_pending'
        return result
    queue = deque([(start, 0)])
    seen = {start}
    best_cost, winners = None, []
    while queue:
        suffix, distance = queue.popleft()
        if best_cost is not None and distance > best_cost:
            break
        records, completed, final = continue_atomic(condition, prefix, suffix, world)
        result['checked_orders'] += 1
        if target_request in completed:
            best_cost = distance
            winners.append((suffix, records, final))
            continue
        if best_cost is not None:
            continue
        for position in range(len(suffix) - 1):
            neighbor = list(suffix)
            neighbor[position], neighbor[position + 1] = neighbor[position + 1], neighbor[position]
            neighbor = tuple(neighbor)
            if neighbor not in seen and causal(prefix + neighbor):
                seen.add(neighbor)
                queue.append((neighbor, distance + 1))
    if winners:
        suffix, records, final = min(winners, key=lambda row: row[0])
        result.update(status='repair_found', cost=best_cost, suffix=list(suffix), continuation=records, final=final)
    return result
