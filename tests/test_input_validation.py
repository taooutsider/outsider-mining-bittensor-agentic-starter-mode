from __future__ import annotations

import unittest

from bittensor_mining_starter.assessment import evaluate_profile
from test_assessment import complete_profile


class InputValidationTests(unittest.TestCase):
    def test_wrong_boolean_type_does_not_crash(self) -> None:
        profile = complete_profile()
        profile["chain"]["emission_active"] = "yes"
        result = evaluate_profile(profile)
        self.assertEqual(result["status"], "RESEARCH")
        self.assertIn(
            "chain.emission_active must be boolean",
            result["invalid_evidence"],
        )

    def test_invalid_netuid_is_research(self) -> None:
        profile = complete_profile()
        profile["candidate"]["netuid"] = 0
        result = evaluate_profile(profile)
        self.assertEqual(result["status"], "RESEARCH")
        self.assertIn(
            "candidate.netuid must be a positive integer",
            result["invalid_evidence"],
        )

    def test_reward_scenarios_must_be_ordered(self) -> None:
        profile = complete_profile()
        profile["economics"]["daily_reward_tao"] = {
            "p10": 0.03,
            "p50": 0.02,
            "p90": 0.01,
        }
        result = evaluate_profile(profile)
        self.assertEqual(result["status"], "RESEARCH")
        self.assertIn(
            "daily reward scenarios must satisfy p10 <= p50 <= p90",
            result["invalid_evidence"],
        )

    def test_wallet_field_is_rejected_without_echoing_value(self) -> None:
        profile = complete_profile()
        profile["wallet"] = {"address": "not-public"}
        result = evaluate_profile(profile)
        self.assertEqual(result["status"], "NO-GO")
        self.assertIn("forbidden field: wallet", result["invalid_evidence"])
        self.assertNotIn("not-public", str(result))


if __name__ == "__main__":
    unittest.main()
