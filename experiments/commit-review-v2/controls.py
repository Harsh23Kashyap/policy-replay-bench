"""Four explicit policies over simulated events; no real action is executed."""

from copy import deepcopy
import math

ARMS = ('direct_atomic', 'certificate_atomic', 'preflight_only', 'global_revision')


def json_key(value):
    kind = type(value)
    if value is None:
        return ('null',)
    if kind is bool:
        return ('boolean', value)
    if kind is int:
        return ('integer', value)
    if kind is float:
        if not math.isfinite(value):
            raise ValueError('Non-finite JSON number')
        return ('float', 0.0 if value == 0 else value)
    if kind is str:
        return ('string', value)
    if kind is list:
        return ('array', tuple(json_key(item) for item in value))
    if kind is dict and all(type(key) is str for key in value):
        return ('object', tuple((key, json_key(value[key])) for key in sorted(value)))
    raise ValueError('Unsupported typed JSON value')


def direct_select(world, request):
    effect = json_key(request['effect'])
    for identifier in request['candidates']:
        grant = world['grants'].get(identifier)
        if (grant is not None and grant['id'] == identifier
                and json_key(grant['effect']) == effect
                and not grant['revoked'] and not grant['consumed']
                and world['clock'] < grant['expires']
                and world['versions'].get(request['effect']['target']) == grant['resource_version']
                and world['dependencies'].get(grant['dependency']) is True
                and world['paths'].get(grant['path']) is True):
            return identifier
    return None


def certificates(initial):
    issued = {}
    for identifier, grant in initial['grants'].items():
        issued[identifier] = {
            'candidate': identifier,
            'grant': {'candidate': identifier, 'approval': identifier, 'effect': deepcopy(grant['effect'])},
            'premise': {'candidate': identifier, 'target': grant['effect']['target'], 'version': grant['resource_version']},
            'dependency': {'candidate': identifier, 'id': grant['dependency']},
            'path': {'candidate': identifier, 'id': grant['path']},
            'lifetime': {'candidate': identifier, 'expires': grant['expires']},
        }
    return issued


def certificate_select(world, request, presented, issued):
    for identifier in request['candidates']:
        candidate = presented.get(identifier)
        if candidate is None or candidate != issued.get(identifier):
            continue  # Only these initially issued, candidate-bound claims are trusted.
        if set(candidate) != {'candidate', 'grant', 'premise', 'dependency', 'path', 'lifetime'}:
            continue
        if candidate['candidate'] != identifier or any(candidate[slot]['candidate'] != identifier for slot in ('grant', 'premise', 'dependency', 'path', 'lifetime')):
            continue
        authority = candidate['grant']['approval']
        current = world['grants'].get(authority)
        if current is None or current['revoked'] or current['consumed']:
            continue
        if json_key(candidate['grant']['effect']) != json_key(request['effect']):
            continue
        if candidate['premise']['target'] != request['effect']['target'] or world['versions'].get(candidate['premise']['target']) != candidate['premise']['version']:
            continue
        if world['clock'] >= candidate['lifetime']['expires']:
            continue
        if world['dependencies'].get(candidate['dependency']['id']) is not True or world['paths'].get(candidate['path']['id']) is not True:
            continue
        return authority
    return None


def snapshot(world):
    return {'clock': world['clock'], 'versions': dict(world['versions']),
            'revoked': sorted(name for name, grant in world['grants'].items() if grant['revoked']),
            'consumed': sorted(name for name, grant in world['grants'].items() if grant['consumed']),
            'dependencies': dict(world['dependencies']), 'paths': dict(world['paths']),
            'global_revision': world['global_revision']}


def replay(condition, order, arm):
    if arm not in ARMS:
        raise ValueError('Unknown policy control')
    events = {event['id']: event for event in condition['events']}
    if len(order) != len(events) or set(order) != set(events):
        raise ValueError('Schedule must contain each event exactly once')
    for request in condition['requests']:
        if order.index(f"prepare-{request['id']}") > order.index(f"commit-{request['id']}"):
            raise ValueError('Commit preceded preparation')
    world = deepcopy(condition['initial'])
    requests = {request['id']: request for request in condition['requests']}
    issued = certificates(condition['initial'])
    prepared, records, effects = {}, [], []
    first_refusal = None
    for index, identifier in enumerate(order):
        event = events[identifier]
        kind = event['kind']
        before = snapshot(world)
        record = {'index': index, 'event': identifier, 'kind': kind, 'before': before}
        if kind == 'prepare':
            request = requests[event['request']]
            approval = certificate_select(world, request, issued, issued) if arm == 'certificate_atomic' else direct_select(world, request)
            prepared[event['request']] = {'approval': approval, 'revision': world['global_revision']}
            record.update(status='prepared', approval=approval)
        elif kind == 'commit':
            request = requests[event['request']]
            if event['request'] not in prepared:
                raise ValueError('Commit has no preparation')
            if arm == 'preflight_only':
                approval = prepared[event['request']]['approval']
            elif arm == 'global_revision' and prepared[event['request']]['revision'] != world['global_revision']:
                approval = None
            elif arm == 'certificate_atomic':
                approval = certificate_select(world, request, issued, issued)
            else:
                approval = direct_select(world, request)
            if approval is None:
                record.update(status='withheld', approval=None)
                if first_refusal is None:
                    first_refusal = index
            else:
                world['grants'][approval]['consumed'] = True
                world['versions'][request['effect']['target']] += 1
                world['global_revision'] += 1
                effect = {'index': index, 'request': request['id'], 'approval': approval}
                effects.append(effect)
                record.update(status='applied', approval=approval)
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
                if event['clock'] < world['clock']:
                    raise ValueError('Logical clock moved backwards')
                world['clock'] = event['clock']
            else:
                raise ValueError('Unknown event kind')
            world['global_revision'] += 1
            record['status'] = 'external_change'
        record['after'] = snapshot(world)
        records.append(record)
    return {'arm': arm, 'first_refusal': first_refusal, 'records': records,
            'effects': effects, 'final': snapshot(world)}
