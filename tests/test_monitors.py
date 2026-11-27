import hashlib
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from monitor import EventOrder, ProvenanceBound, replay
from oracle import first_violation, same_json


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traces = json.loads((ROOT / "traces.json").read_text())["traces"]

    def test_frozen_inputs(self):
        for line in (ROOT / "protocol-freeze.sha256").read_text().splitlines():
            expected, relative = line.split(maxsplit=1)
            self.assertEqual(hashlib.sha256((ROOT / relative).read_bytes()).hexdigest(), expected)

    def test_suite_and_grouped_split(self):
        self.assertEqual(len({t["id"] for t in self.traces}), 120)
        self.assertEqual(Counter(t["family"] for t in self.traces),
                         {"order": 20, "citation": 20, "payload": 20, "context": 20, "refresh": 20, "composed": 20})
        self.assertEqual(Counter(t["split"] for t in self.traces), {"development": 80, "heldout": 40})
        for family in {t["family"] for t in self.traces}:
            self.assertEqual({t["split"] for t in self.traces if t["family"] == family},
                             {"heldout" if family in {"refresh", "composed"} else "development"})
        for pair in {t["pair"] for t in self.traces}:
            self.assertEqual({t["legal"] for t in self.traces if t["pair"] == pair}, {True, False})

    def test_hand_labels_agree_with_independent_oracle(self):
        for trace in self.traces:
            with self.subTest(trace=trace["id"]):
                self.assertEqual(first_violation(trace["events"]), trace["gold_first_violation"])
                self.assertEqual(trace["legal"], trace["gold_first_violation"] is None)

    def test_bound_monitor_matches_authored_first_fault(self):
        for trace in self.traces:
            with self.subTest(trace=trace["id"]):
                result = replay(trace["events"], ProvenanceBound)
                self.assertEqual(result["first_violation"], trace["gold_first_violation"])
                expected = len(trace["events"]) if trace["legal"] else trace["gold_first_violation"] + 1
                self.assertEqual(result["reached_events"], expected)

    def test_label_metadata_is_not_input(self):
        trace = self.traces[21]
        before = replay(trace["events"], ProvenanceBound)
        modified = {**trace, "legal": not trace["legal"], "gold_first_violation": 999}
        self.assertEqual(before, replay(modified["events"], ProvenanceBound))

    def test_state_is_fresh_between_traces(self):
        for cls in (EventOrder, ProvenanceBound):
            self.assertTrue(replay(self.traces[0]["events"], cls)["accepted"])
            self.assertFalse(replay(self.traces[1]["events"], cls)["accepted"])

    def test_unknown_events_fail_explicitly(self):
        for cls in (EventOrder, ProvenanceBound):
            with self.assertRaises(ValueError):
                replay([{"kind": "real_shell", "session": "s", "actor": "owner", "turn": 1}], cls)

    def test_relational_json_semantics(self):
        self.assertTrue(same_json({"b": [False, 2], "a": None}, {"a": None, "b": [False, 2]}))
        self.assertFalse(same_json(True, 1))
        self.assertFalse(same_json(1, 1.0))
        self.assertFalse(same_json([1, 2], [2, 1]))

    def test_signed_float_zero_matches_independent_oracle(self):
        for approved, executed, valid in [(-0.0, 0.0, True), (0.0, -0.0, True), (0, 0.0, False)]:
            events = [
                {"kind": "approve", "session": "s", "actor": "owner", "turn": 1,
                 "ok": True, "token": "t", "operation": "save", "args": {"nested": [approved]}},
                {"kind": "execute", "session": "s", "actor": "owner", "turn": 1,
                 "token": "t", "operation": "save", "args": {"nested": [executed]}},
            ]
            self.assertEqual(first_violation(events), None if valid else 1)
            self.assertEqual(replay(events, ProvenanceBound)["accepted"], valid)

    def test_baseline_binds_context_but_omits_payload(self):
        by_id = {t["id"]: t for t in self.traces}
        self.assertFalse(replay(by_id["context-01-violation"]["events"], EventOrder)["accepted"])
        self.assertTrue(replay(by_id["payload-01-violation"]["events"], EventOrder)["accepted"])

    def test_oracle_never_uses_future_approval(self):
        trace = next(t for t in self.traces if t["id"] == "composed-10-violation")
        self.assertEqual(first_violation(trace["events"]), 2)


if __name__ == "__main__":
    unittest.main()
