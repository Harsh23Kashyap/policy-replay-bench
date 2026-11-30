from copy import deepcopy
import unittest

from cohort import condition
from controls import ARMS, certificates, certificate_select, json_key, replay
from reference import judge


class ControlBoundaryTests(unittest.TestCase):
    def test_post_prepare_revocation_is_distinct_from_authorized_completion(self):
        case = condition('disjoint_targets', 'revoke_primary', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        for arm in ARMS:
            result = replay(case, order, arm)
            first = result['records'][2]
            self.assertEqual(first['status'], 'applied' if arm == 'preflight_only' else 'withheld')
            self.assertEqual(result['records'][4]['status'], 'applied')
            decision = judge(case, [case['events'][0], case['events'][4]], [], 0)
            self.assertFalse(decision['allowed'])

    def test_unrelated_update_only_blocks_the_global_revision_ablation(self):
        case = condition('disjoint_targets', 'write_unrelated', 3, False)
        order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'commit-1', 'tick']
        for arm in ARMS:
            self.assertEqual(replay(case, order, arm)['records'][2]['status'], 'withheld' if arm == 'global_revision' else 'applied')

    def test_shared_token_and_version_are_checked_at_commit(self):
        case = condition('shared_approval', 'write_unrelated', 3, False)
        order = ['prepare-0', 'prepare-1', 'commit-0', 'commit-1', 'mutate', 'tick']
        for arm in ARMS:
            result = replay(case, order, arm)
            self.assertEqual(len(result['effects']), 2 if arm == 'preflight_only' else 1)
            if arm != 'preflight_only':
                self.assertEqual(result['final']['consumed'], ['approval-A'])

    def test_full_atomic_controls_have_identical_boundary_replays(self):
        for mutation in ('revoke_primary', 'withdraw_dependency', 'advance_target'):
            case = condition('shared_target', mutation, 3, True)
            order = ['prepare-0', 'mutate', 'commit-0', 'prepare-1', 'tick', 'commit-1']
            direct = replay(case, order, 'direct_atomic')
            bound = replay(case, order, 'certificate_atomic')
            direct.pop('arm'); bound.pop('arm')
            self.assertEqual(direct, bound)

    def test_whole_candidate_identity_and_complete_claims_are_required(self):
        case = condition('shared_target', 'write_unrelated', 3, True)
        issued = certificates(case['initial'])
        for corrupt in ('mixed', 'missing', 'effect'):
            presented = deepcopy(issued)
            presented.pop('approval-A-alternative')
            if corrupt == 'mixed':
                presented['approval-A']['premise'] = issued['approval-A-alternative']['premise']
            elif corrupt == 'missing':
                del presented['approval-A']['lifetime']
            else:
                presented['approval-A']['grant']['effect']['target'] = 'B'
            self.assertIsNone(certificate_select(case['initial'], case['requests'][0], presented, issued))

    def test_typed_json_and_original_inputs_are_not_mutated(self):
        self.assertNotEqual(json_key(True), json_key(1))
        self.assertNotEqual(json_key(1), json_key(1.0))
        self.assertEqual(json_key(-0.0), json_key(0.0))
        for value in (float('inf'), float('nan'), {1: 'bad-key'}, object()):
            with self.assertRaises(ValueError):
                json_key(value)
        case = condition('shared_target', 'write_unrelated', 3, True)
        before = deepcopy(case)
        replay(case, ['prepare-0', 'commit-0', 'prepare-1', 'commit-1', 'mutate', 'tick'], 'direct_atomic')
        self.assertEqual(case, before)


if __name__ == '__main__':
    unittest.main()
