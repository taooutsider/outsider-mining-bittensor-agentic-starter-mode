"""Read-only environment diagnostics for the starter CLI."""

from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from typing import Any


def _command_version(command: str) -> str | None:
    executable = shutil.which(command)
    if executable is None:
        return None

    try:
        result = subprocess.run(
            [command, "--version"],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return "installed (version unavailable)"

    output = (result.stdout or result.stderr).strip().splitlines()
    return output[0][:160] if output else "installed (version unavailable)"


def run_doctor() -> dict[str, Any]:
    """Return a public-safe diagnostic without inspecting wallet files."""

    system = platform.system()
    python_version = platform.python_version()
    python_tuple = sys.version_info[:2]
    supported_os = system in {"Darwin", "Linux"}
    starter_python_ok = python_tuple >= (3, 10)
    btcli_python_ok = (3, 9) <= python_tuple <= (3, 12)
    git_version = _command_version("git")
    btcli_version = _command_version("btcli")
    docker_version = _command_version("docker")

    checks = [
        {
            "name": "supported_os",
            "required_for_demo": True,
            "status": "pass" if supported_os else "fail",
            "detail": f"{system} is {'supported' if supported_os else 'not supported'}",
        },
        {
            "name": "starter_python",
            "required_for_demo": True,
            "status": "pass" if starter_python_ok else "fail",
            "detail": f"Python {python_version}; starter requires Python 3.10+",
        },
        {
            "name": "btcli_python_range",
            "required_for_demo": False,
            "status": "pass" if btcli_python_ok else "warn",
            "detail": (
                f"Python {python_version}; current official BTCLI guidance "
                "supports Python 3.9-3.12"
            ),
        },
        {
            "name": "git",
            "required_for_demo": True,
            "status": "pass" if git_version else "fail",
            "detail": git_version or "git is not installed",
        },
        {
            "name": "btcli",
            "required_for_demo": False,
            "status": "pass" if btcli_version else "warn",
            "detail": btcli_version or "optional; required only for live chain checks",
        },
        {
            "name": "docker",
            "required_for_demo": False,
            "status": "pass" if docker_version else "warn",
            "detail": docker_version or "optional; required only by some subnet miners",
        },
    ]

    ready = all(
        check["status"] == "pass"
        for check in checks
        if check["required_for_demo"]
    )
    warnings = [check["name"] for check in checks if check["status"] == "warn"]

    return {
        "status": "ready" if ready else "blocked",
        "ready_for_offline_demo": ready,
        "wallet_required": False,
        "network_required": False,
        "gpu_required": False,
        "checks": checks,
        "warnings": warnings,
        "next_action": (
            "Run bts-miner demo"
            if ready
            else "Resolve failed required checks before running the demo"
        ),
    }
