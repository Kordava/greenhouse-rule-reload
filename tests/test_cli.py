"""Verify reload outcomes through one installed command invocation."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipapp

ROOT = Path(__file__).resolve().parents[1]


class ReloadTest(unittest.TestCase):
    """Observe rule changes, measurements, and replay in a single process."""

    def test_invalid_reload_then_accept_and_repeat(self):
        """Continue measuring with the last valid threshold and reject conflicting replay."""
        commands = (ROOT / "examples/commands.jsonl").read_text()
        commands += '{"op":"reload","version":2,"threshold":26}\n'
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / "rules"
            zipapp.create_archive(ROOT / "src", app, interpreter=sys.executable)
            result = subprocess.run([app], input=commands, cwd=directory, text=True,
                                    capture_output=True, check=True, timeout=5)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([row["status"] for row in rows],
                         ["rejected", "measured", "applied", "measured", "unchanged", "rejected"])
        self.assertEqual((rows[1]["cooling"], rows[3]["cooling"]), (True, False))
        self.assertEqual(rows[-1]["threshold"], 25)
