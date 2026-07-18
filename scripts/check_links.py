#!/usr/bin/env python3
"""Check repository-local Markdown links."""

from __future__ import annotations

import re
from pathlib import Path


LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def main() -> int:
    missing: list[str] = []
    checked = 0
    for path in sorted(Path(".").rglob("*.md")):
        if any(part in {".git", ".venv", "build", "dist"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            local = target.split("#", 1)[0]
            if not local:
                continue
            checked += 1
            if not (path.parent / local).resolve().exists():
                missing.append(f"{path}: {target}")

    if missing:
        print("Local Markdown link check failed:")
        for item in missing:
            print(f"- {item}")
        return 1
    print(f"Local Markdown link check passed for {checked} links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
