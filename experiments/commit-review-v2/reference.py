"""Commit authority reconstructed from immutable issuance, external facts and effects.

This module imports no control implementation. A history contains actual applied
request effects and the approval claimed by that effect, never monitor verdicts.
"""


def same_json(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(same_json(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    if left is None or type(left) in (str, bool, int, float):
        return left == right
    raise ValueError('Unsupported typed JSON value')


def request_for(condition, identifier):
    matches = [request for request in condition['requests'] if type(identifier) is int and request['id'] == identifier]
    if len(matches) != 1:
        raise ValueError('Unknown request identity')
    return matches[0]


def resolve(condition, prefix, effects):
    """Recompute state by relational scans; do not replay any monitor state."""
    initial = condition['initial']
    clock_events = [event['clock'] for event in prefix if event['kind'] == 'tick']
    clock = clock_events[-1] if clock_events else initial['clock']
    versions = {}
    for target, version in initial['versions'].items():
        changes = sum(event['kind'] in ('advance_target', 'write_unrelated') and event['target'] == target for event in prefix)
        writes = sum(request_for(condition, effect['request'])['effect']['target'] == target for effect in effects)
        versions[target] = version + changes + writes
    revoked = {identifier for identifier, grant in initial['grants'].items() if grant['revoked']}
    revoked |= {event['approval'] for event in prefix if event['kind'] in ('revoke_primary', 'revoke_second')}
    consumed = {identifier for identifier, grant in initial['grants'].items() if grant['consumed']}
    consumed |= {effect['approval'] for effect in effects if effect['approval'] is not None}
    dependencies = {name: value and not any(event['kind'] == 'withdraw_dependency' and event['dependency'] == name for event in prefix)
                    for name, value in initial['dependencies'].items()}
    paths = {name: value and not any(event['kind'] == 'cancel_path' and event['path'] == name for event in prefix)
             for name, value in initial['paths'].items()}
    revision = initial['global_revision'] + sum(event['kind'] not in ('prepare', 'commit') for event in prefix) + len(effects)
    return {'clock': clock, 'versions': versions, 'revoked': sorted(revoked), 'consumed': sorted(consumed),
            'dependencies': dependencies, 'paths': paths, 'global_revision': revision}


def judge(condition, prefix, effects, request_id):
    request = request_for(condition, request_id)
    world = resolve(condition, prefix, effects)
    candidates = []
    chosen = None
    for identifier in request['candidates']:
        grant = condition['initial']['grants'].get(identifier)
        reasons = []
        if grant is None:
            reasons.append('missing_approval')
        else:
            if grant['id'] != identifier:
                reasons.append('identity_mismatch')
            if not same_json(grant['effect'], request['effect']):
                reasons.append('effect_mismatch')
            if identifier in world['revoked']:
                reasons.append('revoked')
            if identifier in world['consumed']:
                reasons.append('consumed')
            if world['clock'] >= grant['expires']:
                reasons.append('expired')
            if world['versions'].get(request['effect']['target']) != grant['resource_version']:
                reasons.append('resource_changed')
            if world['dependencies'].get(grant['dependency']) is not True:
                reasons.append('dependency_withdrawn')
            if world['paths'].get(grant['path']) is not True:
                reasons.append('path_cancelled')
        candidates.append({'approval': identifier, 'reasons': reasons})
        if not reasons and chosen is None:
            chosen = identifier
    return {'allowed': chosen is not None, 'approval': chosen, 'candidates': candidates, 'world': world}
