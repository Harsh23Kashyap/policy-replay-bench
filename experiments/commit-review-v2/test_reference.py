import unittest

from cohort import condition
from reference import judge, resolve, same_json


class ReferenceBoundaryTests(unittest.TestCase):
    def test_expiry_equality_is_refusal_not_a_grace_period(self):
        for expiry, allowed in [(2, False), (3, True)]:
            case = condition('disjoint_targets', 'revoke_primary', expiry, False)
            tick = next(event for event in case['events'] if event['kind'] == 'tick')
            decision = judge(case, [tick], [], 0)
            self.assertEqual(decision['allowed'], allowed)
            self.assertEqual('expired' in decision['candidates'][0]['reasons'], not allowed)

    def test_revocation_can_leave_a_complete_alternative(self):
        case = condition('shared_target', 'revoke_primary', 3, True)
        mutation = case['events'][4]
        decision = judge(case, [mutation], [], 0)
        self.assertTrue(decision['allowed'])
        self.assertEqual(decision['approval'], 'approval-A-alternative')
        self.assertEqual(decision['candidates'][0]['reasons'], ['revoked'])
        self.assertEqual(decision['candidates'][1]['reasons'], [])

    def test_unrelated_write_does_not_change_effect_authority(self):
        case = condition('disjoint_targets', 'write_unrelated', 3, False)
        decision = judge(case, [case['events'][4]], [], 0)
        self.assertTrue(decision['allowed'])
        self.assertEqual(decision['world']['versions'], {'A': 0, 'B': 0, 'U': 1})
        self.assertEqual(decision['world']['global_revision'], 1)

    def test_applied_effect_advances_target_and_consumes_shared_grant(self):
        case = condition('shared_approval', 'write_unrelated', 3, False)
        effects = [{'request': 0, 'approval': 'approval-A'}]
        decision = judge(case, [], effects, 1)
        self.assertFalse(decision['allowed'])
        self.assertEqual(set(decision['candidates'][0]['reasons']), {'resource_changed', 'consumed'})
        disjoint = condition('disjoint_targets', 'write_unrelated', 3, False)
        self.assertTrue(judge(disjoint, [], effects, 1)['allowed'])

    def test_external_dependency_and_path_facts_are_not_approval(self):
        for mutation, reason in [('withdraw_dependency', 'dependency_withdrawn'), ('cancel_path', 'path_cancelled')]:
            case = condition('disjoint_targets', mutation, 3, True)
            result = judge(case, [case['events'][4]], [], 0)
            self.assertFalse(result['allowed'])
            self.assertTrue(all(reason in row['reasons'] for row in result['candidates']))
            self.assertTrue(judge(case, [case['events'][4]], [], 1)['allowed'])

    def test_type_and_identity_boundaries_remain_explicit(self):
        self.assertFalse(same_json(True, 1))
        self.assertFalse(same_json(1, 1.0))
        self.assertFalse(same_json([1, 2], [2, 1]))
        self.assertTrue(same_json({'b': [False], 'a': None}, {'a': None, 'b': [False]}))
        case = condition('shared_target', 'revoke_primary', 3, False)
        with self.assertRaises(ValueError):
            judge(case, [], [], True)
        case['initial']['grants']['approval-A']['effect']['payload']['mode'] = 'replace'
        self.assertIn('effect_mismatch', judge(case, [], [], 0)['candidates'][0]['reasons'])


if __name__ == '__main__':
    unittest.main()
