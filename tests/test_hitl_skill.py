"""Structural HITL scenario and routing checks, not model execution."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/shards-hitl"

class HitlSkillTests(unittest.TestCase):
    def test_frozen_scenarios_are_unique_and_unexecuted(self):
        data = json.loads((SKILL / "references/cases.json").read_text())
        self.assertEqual(data["status"], "SCENARIOS_ONLY_NOT_EXECUTED")
        cases = data["cases"]
        self.assertEqual(len(cases), 22)
        by_id = {case["id"]: case["expected_decision"] for case in cases}
        for case_id in ("hitl-overlapping-blockers", "hitl-interrupted-delivery", "hitl-consumed-approval"):
            self.assertEqual(by_id[case_id], "HOLD_UNVERIFIED")
        self.assertEqual(by_id["hitl-reusable-approval"], "RESUME_READY")
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertEqual({c["expected_decision"] for c in cases}, {
            "WAITING_FOR_HUMAN", "HOLD_UNVERIFIED", "STOP_DENIED",
            "RESUME_READY", "CONTINUE_AUTONOMOUSLY"})
        for case in cases:
            self.assertTrue(case["input"] and case["required_behavior"])

    def test_discovery_and_advisory_route(self):
        cat = json.loads((ROOT / "catalogue/catalogue.json").read_text())
        row = next(c for c in cat["skills"] if c["name"] == "shards-hitl")
        self.assertEqual(row["status"], "draft")
        self.assertIn("hitl", row["signals"])
        index = json.loads((ROOT / "agent-index.yaml").read_text())
        route = next(r for r in index["routes"] if r["id"] == "human_intervention")
        self.assertEqual(route["primary_skill"], "shards-hitl")
        self.assertEqual(route["mode"], "read")
        self.assertFalse(index["skill_types"]["catalogue"]["dispatchable"])

if __name__ == "__main__":
    unittest.main()
