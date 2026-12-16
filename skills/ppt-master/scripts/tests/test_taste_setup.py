"""Run first-use commands against a disposable home, never the real profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class FirstUse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.path = self.home / ".ppt-master/preferences.json"
        self.script = Path(__file__).resolve().parents[1] / "master7.py"

    def cli(self, *args, data=b"", error=False):
        proc = subprocess.run([sys.executable, "-B", str(self.script), *args],
                              env=dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)),
                              input=data, cwd=self.home, capture_output=True)
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn(b"private-input", proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_read_only_and_memory(self):
        self.assertEqual(self.cli("--explain")["taste_setup"], "first_use")
        self.assertEqual(self.cli("--agent-json", "--explain",
                                  data=b'{"theme":"dark"}')["taste_setup"], "first_use")
        self.assertEqual(self.cli("--defaults-only", "--explain")["taste_setup"], "disabled")
        self.assertFalse(self.path.exists())

    def test_save_reload_and_change(self):
        self.path.parent.mkdir()
        self.path.write_text('{"agent_memory":false,"mode":"guided"}')
        self.assertEqual(self.cli("--explain")["taste_setup"], "first_use")
        result = self.cli("--save-taste", data=b'{"density":"balanced","theme":"dark"}')
        self.assertEqual(result, {"taste_setup": "configured"})
        self.cli("--save-taste", data=b'{"theme":"light"}')
        after = self.cli("--explain")
        self.assertEqual(after["taste_setup"], "configured")
        self.assertFalse(after["agent_memory"])
        self.assertEqual(after["settings"]["theme"], "light")
        self.assertEqual(after["settings"]["density"], "balanced")
        self.assertEqual(after["settings"]["mode"], "guided")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_dismiss_then_reopen(self):
        self.cli("--dismiss-taste")
        self.assertEqual(json.loads(self.path.read_text()), {"ask_taste": False})
        self.assertEqual(self.cli("--explain")["taste_setup"], "dismissed")
        self.cli("--save-taste", data=b'{"style":"editorial"}')
        self.assertEqual(self.cli("--explain")["taste_setup"], "configured")
        self.assertNotIn("ask_taste", self.cli())

    def test_existing_visual_profile(self):
        self.path.parent.mkdir()
        self.path.write_text('{"accent_color":"#123456"}')
        self.assertEqual(self.cli("--explain")["taste_setup"], "configured")

    def test_no_free_text_or_unrelated_controls(self):
        for raw in (b'{}', b'{"style":"private-input"}', b'{"mode":"quick"}',
                    b'{"agent_memory":false}', b'{"theme":"dark","notes":"private-input"}',
                    b'{"filename_language":"auto"}', b'{"animation":"none"}'):
            self.cli("--save-taste", data=raw, error=True)
        self.assertFalse(self.path.exists())

    def test_invalid_file_not_overwritten(self):
        self.path.parent.mkdir()
        self.path.write_text("private-input")
        self.cli("--save-taste", data=b'{"style":"minimal"}', error=True)
        self.assertEqual(self.path.read_text(), "private-input")
