import itertools
import json
import math
from pathlib import Path
import tempfile
import unittest

from cohort import build_cohort, condition, schedules, valid_order, write_cohort


class CohortBoundaryTests(unittest.TestCase):
    def test_all_and_only_the_causal_schedules_are_present(self):
        cohort = build_cohort()
        actual = {tuple(order) for order in cohort['orders']}
        expected = set()
        # Independent construction: place each ordered pair, then the two free events.
        for p0, c0 in itertools.combinations(range(6), 2):
            remaining = set(range(6)) - {p0, c0}
            for p1, c1 in itertools.combinations(sorted(remaining), 2):
                free = sorted(remaining - {p1, c1})
                for extras in [('mutate', 'tick'), ('tick', 'mutate')]:
                    row = [None] * 6
                    for index, value in [(p0, 'prepare-0'), (c0, 'commit-0'), (p1, 'prepare-1'), (c1, 'commit-1'), *zip(free, extras)]:
                        row[index] = value
                    expected.add(tuple(row))
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), math.factorial(6) // 4)
        self.assertEqual(len(actual), len(cohort['orders']))

    def test_complete_cross_product_and_no_outcome_labels(self):
        cohort = build_cohort()
        self.assertEqual(cohort['counts'], {'conditions': 72, 'orders_per_condition': 180, 'schedules': 12960})
        rows = list(schedules(cohort))
        self.assertEqual(len({row['id'] for row in rows}), 12960)
        self.assertEqual(len({item['id'] for item in cohort['conditions']}), 72)
        for item in cohort['conditions']:
            self.assertNotIn('legal', item)
            self.assertNotIn('expected', item)
            self.assertEqual(item['initial']['clock'], 0)
            self.assertEqual(len(item['events']), 6)
        self.assertEqual(build_cohort(), json.loads(json.dumps(cohort)))

    def test_shared_authority_and_alternative_remain_exact(self):
        shared = condition('shared_approval', 'revoke_second', 2, True)
        self.assertEqual(shared['requests'][0]['candidates'], shared['requests'][1]['candidates'])
        self.assertEqual(shared['events'][4]['approval'], 'approval-A')
        self.assertEqual(shared['initial']['grants']['approval-A']['effect'], shared['initial']['grants']['approval-A-alternative']['effect'])
        disjoint = condition('disjoint_targets', 'write_unrelated', 3, False)
        self.assertEqual([r['effect']['target'] for r in disjoint['requests']], ['A', 'B'])
        self.assertEqual(disjoint['events'][4]['target'], 'U')
        self.assertEqual(disjoint['initial']['grants']['approval-B']['dependency'], 'dependency-B')

    def test_invalid_or_duplicate_events_and_ambiguous_types_are_rejected(self):
        self.assertFalse(valid_order(['prepare-0'] * 6))
        self.assertFalse(valid_order(['commit-0', 'prepare-0', 'prepare-1', 'commit-1', 'mutate', 'tick']))
        with self.assertRaises(ValueError):
            condition('shared_approval', 'revoke_primary', True, False)
        with self.assertRaises(ValueError):
            condition('shared_approval', 'revoke_primary', 2, 1)

    def test_cohort_writer_never_overwrites_an_existing_record(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'cohort.json'
            write_cohort(path)
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                write_cohort(path)
            self.assertEqual(path.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
