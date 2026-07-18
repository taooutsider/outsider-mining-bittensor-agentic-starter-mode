from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
