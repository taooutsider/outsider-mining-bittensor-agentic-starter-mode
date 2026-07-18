#!/usr/bin/env python3
"""Fail when public files contain likely credentials or personal workspace data."""

from __future__ import annotations

import re
from pathlib import Path


EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "htmlcov",
}
PATTERNS = {
    "personal_home_path": re.compile(r"/Users/[A-Za-z0-9._-]+"),
    "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "personal_project_identity": re.compile(
        r"\b(?:"
        + "|".join(
            (
                "tiger" + "_" + "codex",
                "tiger" + "_" + "bot",
                "victor" + "lamenha",
                "Miner" + "76",
            )
        )
        + r")\b",
        re.IGNORECASE,
    ),
    "openrouter_secret": re.compile(r"\bsk-or-v1-[A-Za-z0-9_-]{16,}\b"),
    "firecrawl_secret": re.compile(r"\bfc-[A-Za-z0-9]{16,}\b"),
    "provider_secret": re.compile(r"\bcpk_[A-Za-z0-9._-]{16,}\b"),
    "populated_api_env": re.compile(
        r"^(?:TAO_APP|TAOSTATS|CHUTES|OPENROUTER|FIRECRAWL|SCRAPINGDOG)_API_KEY=.+$",
        re.MULTILINE,
    ),
    "ss58_address": re.compile(r"\b5[1-9A-HJ-NP-Za-km-z]{46,48}\b"),
}


def _text_files() -> list[Path]:
    paths: list[Path] = []
    for path in Path(".").rglob("*"):
        if not path.is_file():
            continue
        if any(part in EXCLUDED_PARTS or part.endswith(".egg-info") for part in path.parts):
            continue
        try:
            path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        paths.append(path)
    return sorted(paths)


def main() -> int:
    findings: list[str] = []
    files = _text_files()
    for path in files:
        text = path.read_text(encoding="utf-8")
        for name, pattern in PATTERNS.items():
            if pattern.search(text):
                findings.append(f"{path}: {name}")

    if findings:
        print("Public-safety scan failed:")
        for finding in findings:
            print(f"- {finding}")
        return 1
    print(f"Public-safety scan passed for {len(files)} text files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
