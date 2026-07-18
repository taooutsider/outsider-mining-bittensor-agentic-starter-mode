#!/usr/bin/env python3
"""Compile project Python sources in memory without creating bytecode."""

from __future__ import annotations

from pathlib import Path


def main() -> int:
    roots = ("src", "scripts", "tests")
    paths = sorted(
        path
        for root in roots
        for path in Path(root).rglob("*.py")
        if "__pycache__" not in path.parts
    )
    errors: list[str] = []
    for path in paths:
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except (OSError, SyntaxError, UnicodeError) as exc:
            errors.append(f"{path}: {exc}")

    if errors:
        print("Python syntax check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Python syntax check passed for {len(paths)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
