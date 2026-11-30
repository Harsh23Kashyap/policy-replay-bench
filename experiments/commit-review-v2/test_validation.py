from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from cohort import build_cohort, condition
from controls import replay
from check_replay import check_replay
from inputs import check_cohort, check_condition, read_json


class IndependentValidationTests(unittest.TestCase):
    def test_frozen_cohort_passes_and_missing_condition_or_order_fails(self):
        cohort = build_cohort()
        self.assertIs(check_cohort(cohort), cohort)
        missing = deepcopy(cohort); missing['conditions'][-1] = missing['conditions'][0]
        with self.assertRaisesRegex(ValueError, 'cross product'):
            check_cohort(missing)
        missing = deepcopy(cohort); missing['orders'][-1] = missing['orders'][0]
        with self.assertRaisesRegex(ValueError, 'causal schedule'):
            check_cohort(missing)

    def test_ambiguous_types_unknown_fields_and_duplicate_json_are_rejected(self):
        case = condition('shared_target', 'revoke_primary', 3, False)
        bad = deepcopy(case); bad['initial']['versions']['A'] = False
        with self.assertRaises(ValueError): check_condition(bad)
        bad = deepcopy(case); bad['requests'][0]['id'] = False
        with self.assertRaises(ValueError): check_condition(bad)
        bad = deepcopy(case); bad['legal'] = True
        with self.assertRaises(ValueError): check_condition(bad)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'bad.json'; path.write_text('{"x": 1, "x": 2}')
            with self.assertRaisesRegex(ValueError, 'Repeated JSON key'): read_json(path)
            path.write_text('{"x": NaN}')
            with self.assertRaisesRegex(ValueError, 'Non-finite'): read_json(path)

    def test_unsafe_cached_effect_is_labelled_from_current_state(self):
        case = condition('disjoint_targets', 'revoke_primary', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        report = check_replay(case, order, replay(case, order, 'preflight_only'))
        self.assertEqual(report['counts']['unauthorized_commits'], 1)
        self.assertEqual(report['counts']['authorized_commits'], 1)
        self.assertEqual(report['policy_mismatches'], [])
        self.assertIn('revoked', report['commits'][0]['reference']['candidates'][0]['reasons'])

    def test_wrong_atomic_policy_remains_a_measured_failure(self):
        case = condition('disjoint_targets', 'revoke_primary', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        result = replay(case, order, 'preflight_only')
        result['arm'] = 'certificate_atomic'  # Authored negative control, not an experiment output.
        report = check_replay(case, order, result)
        self.assertEqual(report['counts']['unauthorized_commits'], 1)
        self.assertEqual(len(report['policy_mismatches']), 1)
        self.assertEqual(report['policy_mismatches'][0]['expected_status'], 'withheld')

    def test_omitted_or_forged_state_and_effect_receipts_are_rejected(self):
        case = condition('disjoint_targets', 'write_unrelated', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        original = replay(case, order, 'direct_atomic')
        for corrupt in ('omit', 'before', 'after', 'effects', 'first'):
            bad = deepcopy(original)
            if corrupt == 'omit': bad['records'].pop()
            elif corrupt == 'before': bad['records'][2]['before']['clock'] = 100
            elif corrupt == 'after': bad['records'][2]['after']['versions']['A'] = 0
            elif corrupt == 'effects': bad['effects'] = []
            else: bad['first_refusal'] = 0
            with self.subTest(corrupt=corrupt), self.assertRaises(ValueError):
                check_replay(case, order, bad)

    def test_specificity_refusal_is_not_mislabelled_as_no_authority(self):
        case = condition('disjoint_targets', 'write_unrelated', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        report = check_replay(case, order, replay(case, order, 'global_revision'))
        self.assertEqual(report['counts']['withheld_with_current_authority'], 1)
        self.assertEqual(report['counts']['unauthorized_commits'], 0)
        self.assertEqual(report['policy_mismatches'], [])


if __name__ == '__main__':
    unittest.main()
