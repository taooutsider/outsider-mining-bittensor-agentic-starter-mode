from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest

from bittensor_mining_starter.repo_audit import (
    DEFAULT_LIMITS,
    RepositoryAuditError,
    audit_github_repository,
    parse_github_url,
)
from bittensor_mining_starter.repo_audit_report import render_repo_audit_markdown


def _metadata() -> dict:
    return {
        "requested_url": "https://github.com/example/subnet",
        "canonical_url": "https://github.com/example/subnet",
        "owner": "example",
        "name": "subnet",
        "full_name": "example/subnet",
        "default_branch": "main",
        "commit_sha": "a" * 40,
        "archived": False,
        "fork": False,
        "size_kb": 10,
        "license": "MIT",
        "description": "Synthetic public subnet",
        "pushed_at": "2026-07-17T00:00:00Z",
        "updated_at": "2026-07-17T00:00:00Z",
        "redirected": False,
    }


def _make_archive(path: Path, files: dict[str, str]) -> None:
    with tarfile.open(path, "w:gz") as archive:
        for name, text in files.items():
            payload = text.encode("utf-8")
            member = tarfile.TarInfo(f"example-subnet-sha/{name}")
            member.size = len(payload)
            archive.addfile(member, BytesIO(payload))


def _audit_from_files(files: dict[str, str], **kwargs: object) -> dict:
    with TemporaryDirectory() as temporary:
        fixture = Path(temporary) / "fixture.tar.gz"
        _make_archive(fixture, files)

        def metadata_fetcher(*_args: object) -> dict:
            return _metadata()

        def archive_downloader(
            _metadata_value: dict,
            destination: Path,
            _max_bytes: int,
            _timeout: int,
        ) -> int:
            payload = fixture.read_bytes()
            destination.write_bytes(payload)
            return len(payload)

        return audit_github_repository(
            "https://github.com/example/subnet",
            netuid=999,
            metadata_fetcher=metadata_fetcher,
            archive_downloader=archive_downloader,
            **kwargs,
        )


class RepositoryAuditTests(unittest.TestCase):
    def test_only_public_github_repository_urls_are_accepted(self) -> None:
        parsed = parse_github_url("https://github.com/example/subnet.git")
        self.assertEqual(parsed.canonical_url, "https://github.com/example/subnet")

        invalid = (
            "http://github.com/example/subnet",
            "https://github.com/example/subnet/issues",
            "https://evil.example/example/subnet",
            "https://user:token@github.com/example/subnet",
            "https://github.com/example/subnet?token=secret",
            "https://github.com:99999/example/subnet",
        )
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(RepositoryAuditError):
                    parse_github_url(value)

    def test_static_audit_detects_signals_without_returning_source_secrets(self) -> None:
        secret = "sk-" + "sensitivevalue1234567890"
        audit = _audit_from_files(
            {
                "README.md": (
                    "Run python neurons/miner.py --axon.port 8091. "
                    "A GPU with 16 GB VRAM is required. "
                    "Use Firecrawl and submit a pull request. "
                    "The account age must be 180 days."
                ),
                "neurons/miner.py": (
                    "import torch\n"
                    "if __name__ == '__main__':\n"
                    "    print(torch.cuda.is_available())\n"
                ),
                "neurons/validator.py": (
                    "def reward(): return 1\n"
                    "def score(): return 1\n"
                    "def set_weights(): return None\n"
                ),
                "Dockerfile": "EXPOSE 8091\n",
                "requirements.txt": "torch\nfirecrawl-py\n",
                ".env": f"OPENAI_API_KEY={secret}\n",
            }
        )

        serialized = json.dumps(audit)
        self.assertNotIn(secret, serialized)
        self.assertFalse(audit["findings"]["security"]["source_lines_returned"])
        self.assertFalse(audit["findings"]["security"]["repository_code_executed"])
        self.assertIn(
            "neurons/miner.py", audit["findings"]["miner_entrypoint_candidates"]
        )
        self.assertIn("score_function", audit["findings"]["scoring"]["signals"])
        self.assertEqual(
            audit["findings"]["gpu"]["classification"],
            "required_signals_detected",
        )
        self.assertIn(8091, audit["findings"]["ports"])
        self.assertNotIn(71, audit["findings"]["ports"])
        self.assertIn("firecrawl", audit["findings"]["apis"]["providers"])
        self.assertIn(
            "OPENAI_API_KEY",
            audit["findings"]["apis"]["environment_variables"],
        )
        self.assertIn(
            "github_contribution", audit["findings"]["eligibility"]["signals"]
        )
        self.assertEqual(audit["assessment_profile"]["candidate"]["netuid"], 999)
        self.assertEqual(audit["assessment"]["status"], "RESEARCH")
        self.assertFalse(audit["assessment"]["capital_action_allowed"])
        self.assertTrue(audit["approval_gate"]["approval_required"])

    def test_untrusted_archive_paths_are_sanitized_in_every_output(self) -> None:
        secret = "sk-" + "sensitivefilename123456"
        audit = _audit_from_files(
            {
                f"neurons/miner-`{secret}`.py": "def miner(): pass",
                "docs/line\nbreak.md": "Documentation",
            }
        )
        serialized = json.dumps(audit)
        report = render_repo_audit_markdown(audit)

        self.assertNotIn(secret, serialized)
        self.assertNotIn(secret, report)
        for path in audit["findings"]["miner_entrypoint_candidates"]:
            self.assertNotIn("`", path)
            self.assertNotIn("\n", path)

    def test_markdown_report_is_sanitized_and_explicit_about_limits(self) -> None:
        audit = _audit_from_files({"README.md": "A bounded local task."})
        report = render_repo_audit_markdown(audit)

        self.assertIn("# Repository Audit: example/subnet", report)
        self.assertIn("Code executed: `false`", report)
        self.assertIn("Approval required: `true`", report)
        self.assertIn("does not prove", report)

    def test_conditional_gpu_template_comment_is_not_a_requirement(self) -> None:
        audit = _audit_from_files(
            {
                "neurons/base/neuron.py": (
                    "# If a gpu is required, set the device to cuda:N\n"
                    "self.device = config.neuron.device\n"
                )
            }
        )
        self.assertNotEqual(
            audit["findings"]["gpu"]["classification"],
            "required_signals_detected",
        )
        self.assertIsNone(
            audit["assessment_profile"]["mechanism"]["dedicated_gpu_required"]
        )

    def test_archive_path_traversal_is_rejected(self) -> None:
        with TemporaryDirectory() as temporary:
            fixture = Path(temporary) / "unsafe.tar.gz"
            payload = b"unsafe"
            with tarfile.open(fixture, "w:gz") as archive:
                member = tarfile.TarInfo("root/../../escape.txt")
                member.size = len(payload)
                archive.addfile(member, BytesIO(payload))

            def downloader(
                _metadata_value: dict,
                destination: Path,
                _max_bytes: int,
                _timeout: int,
            ) -> int:
                data = fixture.read_bytes()
                destination.write_bytes(data)
                return len(data)

            with self.assertRaisesRegex(RepositoryAuditError, "unsafe path"):
                audit_github_repository(
                    "https://github.com/example/subnet",
                    metadata_fetcher=lambda *_args: _metadata(),
                    archive_downloader=downloader,
                )

    def test_archive_file_limit_is_enforced(self) -> None:
        with self.assertRaisesRegex(RepositoryAuditError, "archive file limit"):
            _audit_from_files(
                {"README.md": "one", "miner.py": "two"},
                limits={"max_archive_files": 1},
            )

    def test_safety_ceilings_cannot_be_increased(self) -> None:
        with self.assertRaisesRegex(RepositoryAuditError, "no greater than"):
            audit_github_repository(
                "https://github.com/example/subnet",
                limits={
                    "max_download_bytes": DEFAULT_LIMITS["max_download_bytes"] + 1
                },
            )

    def test_invalid_netuid_is_rejected_before_network_access(self) -> None:
        with self.assertRaisesRegex(RepositoryAuditError, "positive integer"):
            audit_github_repository(
                "https://github.com/example/subnet",
                netuid=0,
            )


if __name__ == "__main__":
    unittest.main()
