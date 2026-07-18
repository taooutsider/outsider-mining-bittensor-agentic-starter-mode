from __future__ import annotations

import json
import unittest
from pathlib import Path

from bittensor_mining_starter.assessment import evaluate_profile


class ExampleTests(unittest.TestCase):
    def test_all_example_profiles_are_valid_json_and_never_register(self) -> None:
        paths = sorted(Path("examples").glob("*.json"))
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            with self.subTest(path=path):
                profile = json.loads(path.read_text(encoding="utf-8"))
                result = evaluate_profile(profile)
                self.assertNotEqual(result["status"], "GO-REGISTER")
                self.assertFalse(result["capital_action_allowed"])

    def test_axon_example_explains_operator_mismatch(self) -> None:
        path = Path("examples/profile.axon-api.example.json")
        result = evaluate_profile(json.loads(path.read_text(encoding="utf-8")))
        self.assertEqual(result["status"], "NO-GO")
        self.assertIn("public endpoint", result["blockers"][0].lower())


if __name__ == "__main__":
    unittest.main()
