from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_study
from analysis import add, empty_summary
from validate_run import validate


class RunBoundaryTests(unittest.TestCase):
    def test_unregistered_run_stops_before_creating_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(run_study, 'ROOT', root):
                with self.assertRaises(FileNotFoundError):
                    run_study.run(root / 'output')
            self.assertFalse((root / 'output').exists())

    def test_changed_registered_file_is_rejected_before_scoring(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'registration.json').write_text('{"status":"frozen_before_scoring","files":{}}')
            with patch.object(run_study, 'ROOT', root), self.assertRaisesRegex(ValueError, 'omits'):
                run_study.registration()

    def test_failed_policy_counts_survive_aggregation(self):
        summary = empty_summary()
        from analysis import ARMS
        checks = {arm: {'events_checked': 6, 'policy_mismatches': [{'index': 2}] if arm == 'certificate_atomic' else [],
                        'counts': {'authorized_commits': 0, 'unauthorized_commits': 1, 'withheld_commits': 1, 'withheld_with_current_authority': 0}}
                  for arm in ARMS}
        add(summary, 'authored-negative-fixture', checks, False, 'fixture-schedule')
        self.assertEqual(summary['atomic_replays_different'], 1)
        self.assertEqual(summary['atomic_replays_equal'], 0)
        self.assertEqual(summary['arms']['certificate_atomic']['policy_mismatches'], 1)
        self.assertEqual(summary['arms']['certificate_atomic']['unauthorized_commits'], 1)
        self.assertEqual(summary['first_disagreements'], ['fixture-schedule'])


if __name__ == '__main__':
    unittest.main()
