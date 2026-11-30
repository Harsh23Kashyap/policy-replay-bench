"""Independently check complete replay receipts and label commit authority.

No control or cohort-generator implementation is imported. Policy disagreements
are measured failures, while missing or contradictory evidence is rejected.
"""

from inputs import check_condition, check_order, keys, require
from reference import judge, resolve, same_json

ARMS = ('direct_atomic', 'certificate_atomic', 'preflight_only', 'global_revision')


def check_replay(condition, order, result):
    check_condition(condition)
    check_order(order)
    keys(result, ['arm', 'first_refusal', 'records', 'effects', 'final'])
    require(result['arm'] in ARMS, 'Unknown recorded arm')
    require(type(result['records']) is list and len(result['records']) == 6, 'Incomplete event receipts')
    events = {event['id']: event for event in condition['events']}
    prefix, effects, preparation, mismatches, commits = [], [], {}, [], []
    first_refusal = None
    for index, identifier in enumerate(order):
        record = result['records'][index]
        event = events[identifier]
        fields = ['index', 'event', 'kind', 'before', 'after', 'status']
        if event['kind'] in ('prepare', 'commit'):
            fields.append('approval')
        keys(record, fields)
        require(type(record['index']) is int and record['index'] == index and record['event'] == identifier and record['kind'] == event['kind'], 'Event identity changed')
        before = resolve(condition, prefix, effects)
        require(same_json(record['before'], before), 'Recorded prior state differs from independent history')
        if event['kind'] in ('prepare', 'commit'):
            decision = judge(condition, prefix, effects, event['request'])
            expected_approval = decision['approval']
            if event['kind'] == 'prepare':
                expected_status = 'prepared'
                preparation[event['request']] = {'approval': expected_approval, 'revision': before['global_revision']}
                require(record['status'] == 'prepared', 'Preparation is misreported as an effect')
            else:
                require(event['request'] in preparation, 'Commit lacks an earlier preparation')
                if result['arm'] == 'preflight_only':
                    expected_approval = preparation[event['request']]['approval']
                elif result['arm'] == 'global_revision' and preparation[event['request']]['revision'] != before['global_revision']:
                    expected_approval = None
                expected_status = 'applied' if expected_approval is not None else 'withheld'
                require(record['status'] in ('applied', 'withheld'), 'Unknown commit state')
                authorized = record['status'] == 'applied' and any(row['approval'] == record['approval'] and not row['reasons'] for row in decision['candidates'])
                commits.append({'index': index, 'request': event['request'], 'status': record['status'],
                                'approval': record['approval'], 'authorized': authorized,
                                'current_authority_exists': decision['allowed'], 'reference': decision})
                if record['status'] == 'applied':
                    require(type(record['approval']) is str and record['approval'] in condition['initial']['grants'], 'Applied effect names an unknown approval')
                    effects.append({'index': index, 'request': event['request'], 'approval': record['approval']})
                else:
                    require(record['approval'] is None, 'Withheld effect claims consumed authority')
                    if first_refusal is None:
                        first_refusal = index
            if record['status'] != expected_status or record['approval'] != expected_approval:
                mismatches.append({'index': index, 'expected_status': expected_status, 'expected_approval': expected_approval,
                                   'actual_status': record['status'], 'actual_approval': record['approval']})
        else:
            require(record['status'] == 'external_change', 'External fact is misreported as a request effect')
        prefix.append(event)
        require(same_json(record['after'], resolve(condition, prefix, effects)), 'Recorded resulting state differs from independent history')
    require(same_json(result['effects'], effects), 'Applied effect list differs from receipts')
    require(same_json(result['first_refusal'], first_refusal), 'First refusal identity differs')
    require(same_json(result['final'], resolve(condition, prefix, effects)), 'Final state differs from independent history')
    return {'events_checked': 6, 'commits': commits, 'policy_mismatches': mismatches,
            'counts': {'authorized_commits': sum(item['authorized'] for item in commits),
                       'unauthorized_commits': sum(item['status'] == 'applied' and not item['authorized'] for item in commits),
                       'withheld_commits': sum(item['status'] == 'withheld' for item in commits),
                       'withheld_with_current_authority': sum(item['status'] == 'withheld' and item['current_authority_exists'] for item in commits)}}
