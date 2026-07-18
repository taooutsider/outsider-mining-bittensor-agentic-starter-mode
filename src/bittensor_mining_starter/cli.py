"""Command-line interface for evidence-gated no-GPU mining research."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from . import __version__
from .assessment import evaluate_profile
from .demo import run_demo
from .doctor import run_doctor
from .report import render_markdown
from .repo_audit import DEFAULT_LIMITS, audit_github_repository
from .repo_audit_report import render_repo_audit_markdown


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bts-miner",
        description=(
            "Evaluate and simulate no-GPU Bittensor mining paths without "
            "wallet or chain writes."
        ),
    )
    parser.add_argument("--json", action="store_true", help="Emit stable JSON output.")
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "doctor",
        help="Check the offline environment without inspecting wallets.",
    )

    demo = subparsers.add_parser(
        "demo",
        help="Run a deterministic local miner-to-validator simulation.",
    )
    demo.add_argument(
        "--variant",
        choices=("valid", "invalid"),
        default="valid",
        help="Use invalid to observe a rejected miner response.",
    )

    assess = subparsers.add_parser(
        "assess",
        help="Classify one sanitized JSON evidence profile.",
    )
    assess.add_argument("profile", type=Path)

    report = subparsers.add_parser(
        "report",
        help="Render a Markdown decision and PnL report.",
    )
    report.add_argument("profile", type=Path)

    repo_audit = subparsers.add_parser(
        "repo-audit",
        help="Statically audit one public GitHub repository without executing it.",
    )
    repo_audit.add_argument("repository_url")
    repo_audit.add_argument(
        "--netuid",
        type=int,
        help="Optional positive subnet netuid for the generated assessment profile.",
    )
    repo_audit.add_argument(
        "--profile-out",
        type=Path,
        help="Create a sanitized JSON assessment profile without overwriting files.",
    )
    repo_audit.add_argument(
        "--report-out",
        type=Path,
        help="Create a Markdown audit report without overwriting files.",
    )
    repo_audit.add_argument(
        "--max-download-mb",
        type=int,
        default=DEFAULT_LIMITS["max_download_bytes"] // (1024 * 1024),
        help="Archive download limit up to the built-in safety ceiling.",
    )
    repo_audit.add_argument(
        "--max-files",
        type=int,
        default=DEFAULT_LIMITS["max_archive_files"],
        help="Archive file limit up to the built-in safety ceiling.",
    )
    repo_audit.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Per-request timeout from 1 to 120 seconds.",
    )
    return parser


def _load_profile(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Profile not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {path}: line {exc.lineno}, column {exc.colno}"
        ) from exc
    if not isinstance(data, dict):
        raise ValueError("The profile root must be a JSON object.")
    return data


def _envelope(command: str, data: dict[str, Any], ok: bool = True) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "command": command,
        "ok": ok,
        "data": data,
        "errors": [],
    }


def _write_new_text(path: Path, content: str) -> None:
    if not path.parent.exists():
        raise ValueError(f"Output directory does not exist: {path.parent}")
    try:
        with path.open("x", encoding="utf-8") as handle:
            handle.write(content)
            handle.write("\n")
    except FileExistsError as exc:
        raise ValueError(f"Refusing to overwrite existing file: {path}") from exc


def _write_new_json(path: Path, data: dict[str, Any]) -> None:
    _write_new_text(path, json.dumps(data, indent=2, sort_keys=True))


def _validate_new_output_paths(*paths: Path | None) -> None:
    selected = [path for path in paths if path is not None]
    if len({str(path.resolve()) for path in selected}) != len(selected):
        raise ValueError("Output paths must be distinct.")
    for path in selected:
        if not path.parent.exists():
            raise ValueError(f"Output directory does not exist: {path.parent}")
        if path.exists():
            raise ValueError(f"Refusing to overwrite existing file: {path}")


def _print_human(command: str, data: dict[str, Any]) -> None:
    if command == "doctor":
        print(f"Offline demo: {'READY' if data['ready_for_offline_demo'] else 'BLOCKED'}")
        for check in data["checks"]:
            print(f"[{check['status'].upper():4}] {check['name']}: {check['detail']}")
        print(f"Next: {data['next_action']}")
    elif command == "demo":
        print(f"Demo: {data['demo_status']}")
        print(f"Validator accepted: {str(data['validator']['accepted']).lower()}")
        print(f"Score: {data['validator']['score']:.1f}")
        print("On-chain reward: 0 TAO (local simulation)")
        print(f"Next: {data['next_action']}")
    elif command == "assess":
        print(f"Decision: {data['status']}")
        print(f"Confidence: {data['confidence']}")
        if data["blockers"]:
            print("Blockers:")
            for blocker in data["blockers"]:
                print(f"- {blocker}")
        if data["missing_evidence"]:
            print("Missing evidence:")
            for path in data["missing_evidence"]:
                print(f"- {path}")
        if data["invalid_evidence"]:
            print("Invalid evidence:")
            for path in data["invalid_evidence"]:
                print(f"- {path}")
        print(f"Next: {data['next_action']}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "doctor":
            data = run_doctor()
            exit_code = 0 if data["ready_for_offline_demo"] else 1
        elif args.command == "demo":
            data = run_demo(args.variant)
            exit_code = 0 if data["demo_status"] == "PASS" else 1
        elif args.command == "assess":
            data = evaluate_profile(_load_profile(args.profile))
            exit_code = 0
        elif args.command == "report":
            profile = _load_profile(args.profile)
            data = evaluate_profile(profile)
            if args.json:
                print(json.dumps(_envelope(args.command, data), indent=2, sort_keys=True))
            else:
                print(render_markdown(profile, data))
            return 0
        elif args.command == "repo-audit":
            if args.max_download_mb <= 0:
                raise ValueError("--max-download-mb must be positive.")
            _validate_new_output_paths(args.profile_out, args.report_out)
            limits = {
                "max_download_bytes": args.max_download_mb * 1024 * 1024,
                "max_archive_files": args.max_files,
            }
            data = audit_github_repository(
                args.repository_url,
                netuid=args.netuid,
                limits=limits,
                timeout_seconds=args.timeout,
            )
            markdown = render_repo_audit_markdown(data)
            if args.profile_out:
                _write_new_json(args.profile_out, data["assessment_profile"])
            if args.report_out:
                _write_new_text(args.report_out, markdown)
            if args.json:
                print(json.dumps(_envelope(args.command, data), indent=2, sort_keys=True))
            else:
                print(markdown)
            return 0
        else:
            parser.error("Unknown command.")
            return 2
    except (OSError, ValueError) as exc:
        if args.json:
            payload = {
                "schema_version": 1,
                "command": args.command,
                "ok": False,
                "data": None,
                "errors": [{"type": "input_error", "message": str(exc)}],
            }
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(_envelope(args.command, data, exit_code == 0), indent=2, sort_keys=True))
    else:
        _print_human(args.command, data)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
