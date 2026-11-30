"""Aggregate independently checked counts; no population inference."""

ARMS = ('direct_atomic', 'certificate_atomic', 'preflight_only', 'global_revision')
FIELDS = ('authorized_commits', 'unauthorized_commits', 'withheld_commits', 'withheld_with_current_authority')


def empty_counts():
    return {'schedules': 0, 'events_checked': 0, 'policy_mismatches': 0, **{name: 0 for name in FIELDS}}


def empty_summary():
    return {'scope': 'All schedules in a fixed authored finite universe; not independent samples or deployment rates',
            'schedules': 0, 'atomic_replays_equal': 0, 'atomic_replays_different': 0,
            'arms': {arm: empty_counts() for arm in ARMS}, 'conditions': {}, 'first_disagreements': []}


def add(summary, condition_id, checks, equal, schedule_id):
    summary['schedules'] += 1
    summary['atomic_replays_equal' if equal else 'atomic_replays_different'] += 1
    if not equal and len(summary['first_disagreements']) < 10:
        summary['first_disagreements'].append(schedule_id)
    group = summary['conditions'].setdefault(condition_id, {arm: empty_counts() for arm in ARMS})
    for arm in ARMS:
        checked = checks[arm]
        for totals in (summary['arms'][arm], group[arm]):
            totals['schedules'] += 1
            totals['events_checked'] += checked['events_checked']
            totals['policy_mismatches'] += len(checked['policy_mismatches'])
            for field in FIELDS:
                totals[field] += checked['counts'][field]
