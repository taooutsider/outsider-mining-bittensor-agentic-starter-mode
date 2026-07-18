import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "no-gpu-case-studies.json"


class CatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.candidates = self.catalog["candidates"]

    def test_catalog_contains_the_five_versioned_case_studies(self) -> None:
        self.assertEqual(self.catalog["catalog_version"], "1.1.0")
        self.assertEqual(len(self.candidates), 5)
        self.assertEqual(
            {candidate["netuid"] for candidate in self.candidates},
            {71, 74, 82, 100, 107},
        )

    def test_catalog_records_unique_commit_evidence(self) -> None:
        canonical_urls = {
            candidate["canonical_url"] for candidate in self.candidates
        }
        commit_shas = {candidate["commit_sha"] for candidate in self.candidates}
        self.assertEqual(len(canonical_urls), 5)
        self.assertEqual(len(commit_shas), 5)
        for candidate in self.candidates:
            self.assertRegex(candidate["commit_sha"], r"^[0-9a-f]{40}$")
            self.assertRegex(
                candidate["audited_at_utc"],
                r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$",
            )

    def test_catalog_does_not_claim_current_viability_or_profit(self) -> None:
        for candidate in self.candidates:
            self.assertEqual(candidate["status"], "REVALIDATE_BEFORE_USE")
            self.assertEqual(
                candidate["no_gpu_claim"],
                "HISTORICAL_PATH_NOT_CURRENTLY_PROVEN",
            )
            self.assertEqual(
                candidate["current_chain_state"],
                "NOT_CHECKED_BY_REPOSITORY_AUDIT",
            )

    def test_sn100_redirect_is_preserved(self) -> None:
        sn100 = next(
            candidate
            for candidate in self.candidates
            if candidate["netuid"] == 100
        )
        self.assertTrue(sn100["redirected"])
        self.assertEqual(
            sn100["canonical_url"],
            "https://github.com/BaseIntelligence/agent-challenge",
        )

    def test_catalog_has_no_secret_or_wallet_fields(self) -> None:
        serialized = json.dumps(self.catalog, sort_keys=True).lower()
        forbidden_fields = (
            "api_key",
            "access_token",
            "secret_key",
            "secretphrase",
            "mnemonic",
            "coldkey",
            "hotkey",
            "wallet_address",
        )
        for field in forbidden_fields:
            self.assertNotIn(f'"{field}"', serialized)
        self.assertIsNone(re.search(r"\b5[1-9A-HJ-NP-Za-km-z]{46,48}\b", serialized))


if __name__ == "__main__":
    unittest.main()
