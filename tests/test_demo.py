from __future__ import annotations

import unittest

from bittensor_mining_starter.demo import run_demo


class DemoTests(unittest.TestCase):
    def test_valid_demo_proves_only_local_flow(self) -> None:
        result = run_demo()
        self.assertEqual(result["demo_status"], "PASS")
        self.assertTrue(result["validator"]["accepted"])
        self.assertEqual(result["validator"]["score"], 1.0)
        self.assertFalse(result["economics"]["wallet_used"])
        self.assertEqual(result["economics"]["on_chain_reward_tao"], 0.0)
        self.assertIn("profitability", result["flow_not_proven"])

    def test_invalid_demo_is_rejected(self) -> None:
        result = run_demo("invalid")
        self.assertEqual(result["demo_status"], "FAIL")
        self.assertFalse(result["validator"]["accepted"])
        self.assertEqual(result["validator"]["score"], 0.0)


if __name__ == "__main__":
    unittest.main()
