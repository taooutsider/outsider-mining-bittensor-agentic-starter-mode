from __future__ import annotations

import unittest

from bittensor_mining_starter.assessment import evaluate_profile
from bittensor_mining_starter.report import render_markdown


class ReportTests(unittest.TestCase):
    def test_missing_identity_uses_readable_fallbacks(self) -> None:
        profile = {"schema_version": 1, "candidate": {"name": None, "netuid": None}}
        report = render_markdown(profile, evaluate_profile(profile))

        self.assertIn("# Subnet Assessment: Unknown", report)
        self.assertIn("- Netuid: `unknown`", report)
        self.assertNotIn("Assessment: None", report)

    def test_complete_evidence_has_no_gap(self) -> None:
        profile = {
            "candidate": {"name": "Candidate", "netuid": 1},
        }
        assessment = {
            "status": "GO-DEMO",
            "confidence": "medium",
            "candidate_score": None,
            "reasons": [],
            "blockers": [],
            "missing_evidence": [],
            "invalid_evidence": [],
            "pnl": {
                "scenarios": {
                    name: {
                        "daily_reward_usd": 0,
                        "daily_recurring_cost_usd": 0,
                        "daily_amortized_burn_usd": 0,
                        "daily_net_usd": 0,
                        "break_even_days": None,
                    }
                    for name in ("p10", "p50", "p90")
                }
            },
            "warnings": [],
            "next_action": "Run a demo.",
        }

        report = render_markdown(profile, assessment)
        self.assertIn("## Evidence Gaps\n- None recorded.", report)


if __name__ == "__main__":
    unittest.main()
