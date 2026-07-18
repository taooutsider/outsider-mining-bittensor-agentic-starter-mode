from __future__ import annotations

import unittest

from bittensor_mining_starter.assessment import calculate_pnl, evaluate_profile


def complete_profile() -> dict:
    return {
        "schema_version": 1,
        "candidate": {
            "netuid": 9876,
            "name": "Test Candidate",
            "official_repository": "https://example.com/repo",
            "evidence_fresh": True,
            "example_only": False,
        },
        "chain": {
            "emission_active": True,
            "miner_allocation_active": True,
            "active_validators": 3,
            "active_miners": 10,
            "positive_incentive_miners": 4,
            "registration_open": True,
            "registration_burn_tao": 0.01,
        },
        "mechanism": {
            "validator_code_reviewed": True,
            "scoring_path_verified": True,
            "dedicated_gpu_required": False,
            "public_endpoint_required": False,
            "continuous_uptime_required": False,
            "paid_api_required": False,
            "temporary_blockers": [],
            "structural_blockers": [],
        },
        "simulation": {
            "available": True,
            "passed": True,
            "method": "test fixture",
        },
        "economics": {
            "tao_price_usd": 250,
            "daily_reward_tao": {"p10": 0.002, "p50": 0.02, "p90": 0.04},
            "daily_api_cost_usd": 0,
            "daily_infra_cost_usd": 0,
            "daily_compute_cost_usd": 0,
            "amortization_days": 30,
        },
        "operator": {
            "dedicated_gpu_available": False,
            "public_endpoint_available": False,
            "continuous_uptime_available": False,
            "max_daily_api_cost_usd": 1,
            "max_daily_infra_cost_usd": 1,
            "max_registration_burn_tao": 0.05,
            "max_break_even_days": 30,
        },
        "security": {
            "coldkey_on_miner_host": False,
            "human_approval_required": True,
            "secrets_in_profile": False,
        },
    }


class AssessmentTests(unittest.TestCase):
    def test_complete_positive_profile_reaches_approval_gate(self) -> None:
        result = evaluate_profile(complete_profile())
        self.assertEqual(result["status"], "GO-REGISTER")
        self.assertFalse(result["capital_action_allowed"])

    def test_inactive_emission_waits(self) -> None:
        profile = complete_profile()
        profile["chain"]["emission_active"] = False
        self.assertEqual(evaluate_profile(profile)["status"], "WAIT")

    def test_gpu_mismatch_is_no_go(self) -> None:
        profile = complete_profile()
        profile["mechanism"]["dedicated_gpu_required"] = True
        self.assertEqual(evaluate_profile(profile)["status"], "NO-GO")

    def test_failed_simulation_returns_go_demo(self) -> None:
        profile = complete_profile()
        profile["simulation"]["passed"] = False
        self.assertEqual(evaluate_profile(profile)["status"], "GO-DEMO")

    def test_example_can_never_authorize_registration(self) -> None:
        profile = complete_profile()
        profile["candidate"]["example_only"] = True
        self.assertEqual(evaluate_profile(profile)["status"], "GO-DEMO")

    def test_example_can_still_explain_structural_mismatch(self) -> None:
        profile = complete_profile()
        profile["candidate"]["example_only"] = True
        profile["mechanism"]["public_endpoint_required"] = True
        self.assertEqual(evaluate_profile(profile)["status"], "NO-GO")

    def test_missing_evidence_returns_research(self) -> None:
        result = evaluate_profile({"schema_version": 1})
        self.assertEqual(result["status"], "RESEARCH")
        self.assertIn("candidate.netuid", result["missing_evidence"])

    def test_negative_p50_is_no_go(self) -> None:
        profile = complete_profile()
        profile["economics"]["daily_reward_tao"]["p10"] = 0
        profile["economics"]["daily_reward_tao"]["p50"] = 0
        self.assertEqual(evaluate_profile(profile)["status"], "NO-GO")

    def test_live_reward_chain_is_proven_separately(self) -> None:
        profile = complete_profile()
        profile["runtime"] = {
            "registered": True,
            "valid_work_observed": True,
            "positive_score_observed": True,
            "positive_incentive_observed": True,
            "positive_reward_observed": True,
        }
        self.assertEqual(evaluate_profile(profile)["status"], "LIVE-PROVEN")

    def test_pnl_includes_registration_burn(self) -> None:
        pnl = calculate_pnl(complete_profile())
        self.assertEqual(pnl["registration_burn_usd"], 2.5)
        self.assertGreater(pnl["scenarios"]["p50"]["daily_net_usd"], 0)


if __name__ == "__main__":
    unittest.main()
