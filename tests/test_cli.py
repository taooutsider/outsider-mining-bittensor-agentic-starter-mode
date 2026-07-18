from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from bittensor_mining_starter.cli import main


class CliTests(unittest.TestCase):
    def test_json_demo_envelope(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main(["--json", "demo"])
        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["command"], "demo")

    def test_invalid_profile_is_machine_readable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text("{", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = main(["--json", "assess", str(path)])
        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 2)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["errors"][0]["type"], "input_error")

    def test_human_error_uses_stderr(self) -> None:
        error = io.StringIO()
        with redirect_stderr(error):
            exit_code = main(["assess", "missing.json"])
        self.assertEqual(exit_code, 2)
        self.assertIn("Profile not found", error.getvalue())

    def test_repo_audit_writes_profile_and_report_without_overwrite(self) -> None:
        audit = {
            "repository": {
                "full_name": "example/subnet",
                "canonical_url": "https://github.com/example/subnet",
                "default_branch": "main",
                "commit_sha": "a" * 40,
                "archived": False,
            },
            "audited_at_utc": "2026-07-17T00:00:00+00:00",
            "inventory": {
                "archive_members": 1,
                "archive_files": 1,
                "text_candidates": 1,
                "text_files_analyzed": 1,
            },
            "limits": {"download_bytes": 100},
            "findings": {
                "miner_entrypoint_candidates": [],
                "validator_scoring_candidates": [],
                "scoring": {"signals": []},
                "gpu": {
                    "classification": "not_detected_not_proven_absent",
                    "signals": [],
                },
                "uptime": {"classification": "not_detected_not_proven_absent"},
                "ports": [],
                "apis": {"providers": [], "environment_variables": []},
                "eligibility": {"signals": []},
                "dependencies": {
                    "manifest_files": [],
                    "docker_files": [],
                    "direct_git_dependency_files": [],
                    "install_script_files": [],
                },
            },
            "assessment_profile": {"schema_version": 1},
            "assessment": {
                "status": "RESEARCH",
                "missing_evidence": ["candidate.netuid"],
            },
            "warnings": [],
            "approval_gate": {
                "approval_required": True,
                "proposed_next_action": "Verify evidence.",
                "blocked_without_approval": ["execute_repository_code"],
            },
        }
        with tempfile.TemporaryDirectory() as temporary:
            profile = Path(temporary) / "profile.json"
            report = Path(temporary) / "report.md"
            with patch(
                "bittensor_mining_starter.cli.audit_github_repository",
                return_value=audit,
            ):
                output = io.StringIO()
                with redirect_stdout(output):
                    exit_code = main(
                        [
                            "repo-audit",
                            "https://github.com/example/subnet",
                            "--profile-out",
                            str(profile),
                            "--report-out",
                            str(report),
                        ]
                    )
                self.assertEqual(exit_code, 0)
                self.assertTrue(profile.is_file())
                self.assertTrue(report.is_file())
                self.assertIn("Repository Audit", output.getvalue())

                error = io.StringIO()
                with redirect_stderr(error):
                    second_exit = main(
                        [
                            "repo-audit",
                            "https://github.com/example/subnet",
                            "--profile-out",
                            str(profile),
                        ]
                    )
                self.assertEqual(second_exit, 2)
                self.assertIn("Refusing to overwrite", error.getvalue())

    def test_repo_audit_rejects_duplicate_output_paths_before_network(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output_path = str(Path(temporary) / "output.json")
            with patch(
                "bittensor_mining_starter.cli.audit_github_repository"
            ) as audit_mock:
                error = io.StringIO()
                with redirect_stderr(error):
                    exit_code = main(
                        [
                            "repo-audit",
                            "https://github.com/example/subnet",
                            "--profile-out",
                            output_path,
                            "--report-out",
                            output_path,
                        ]
                    )
            self.assertEqual(exit_code, 2)
            audit_mock.assert_not_called()
            self.assertIn("must be distinct", error.getvalue())


if __name__ == "__main__":
    unittest.main()
