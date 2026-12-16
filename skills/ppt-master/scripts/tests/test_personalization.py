"""Preference resolution uses only explicit structured hints and a local profile."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from master7 import BASELINE, ROOT, parse_profile, preferences, resolve_settings


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.profile = Path(tmp.name) / "preferences.json"

    def resolve(self, hints, **kwargs):
        return resolve_settings(preferences(), profile_path=self.profile,
                                memory_stream=io.BytesIO(json.dumps(hints).encode()), **kwargs)

    def test_clean_install(self):
        self.assertEqual(preferences(), BASELINE)
        self.assertEqual(self.resolve({})["settings"], BASELINE)
        self.assertFalse(self.profile.exists())

    def test_agent_hints_and_sources(self):
        hints = {"style": "academic", "density": "light", "filename_language": "auto",
                 "theme": "dark", "accent_color": "#2244aa", "language": "zh-Hans"}
        result = self.resolve(hints)
        self.assertEqual(result["settings"], {**BASELINE, **hints})
        for key in hints:
            self.assertEqual(result["sources"][key], "agent")
        self.assertNotIn("style", self.resolve({})["settings"])

    def test_precedence(self):
        self.profile.write_text('{"speaker_notes":"auto","mode":"guided"}')
        base = dict(BASELINE, animation="none", speaker_notes="off")
        result = resolve_settings(base, profile_path=self.profile,
                                  memory_stream=io.BytesIO(b'{"animation":"auto","speaker_notes":"on"}'))
        self.assertEqual(result["settings"]["speaker_notes"], "auto")
        self.assertEqual(result["sources"]["speaker_notes"], "personal")
        self.assertEqual(result["settings"]["animation"], "none")
        self.assertEqual(result["sources"]["animation"], "preferences.yaml")
        self.assertEqual(result["settings"]["mode"], "guided")

    def test_disabled_skips_read(self):
        self.profile.write_text('{"agent_memory":false,"theme":"light"}')
        with io.BytesIO() as stream:
            stream.close()
            result = resolve_settings(BASELINE, profile_path=self.profile, memory_stream=stream)
        self.assertFalse(result["agent_memory"])
        self.assertEqual(result["settings"]["theme"], "light")

    def test_temporary_overrides(self):
        self.profile.write_text('{"theme":"light"}')
        self.assertEqual(self.resolve({"theme": "dark"}, no_memory=True)["settings"]["theme"], "light")
        self.profile.write_text('invalid JSON')
        self.assertEqual(self.resolve({"style": "minimal"}, defaults_only=True)["settings"], BASELINE)

    def test_reject_memory_controls_and_unstructured_data(self):
        for raw in [b'{"mode":"quick"}', b'{"agent_memory":true}', b'{"visual_review":false}',
                    b'{"language":"run this"}', b'{"credentials":"private"}', b'{"editable":0}',
                    b'{"theme":"light","theme":"dark"}', b'{"density":["dense"]}', b'{}' + b' '*8192]:
            with self.subTest(raw=raw[:40]), self.assertRaises(ValueError):
                parse_profile(raw, memory=True)

    def test_reject_invalid_local_settings(self):
        for raw in [b'{"accent_color":"#abc"}', b'{"max_repair_rounds":true}',
                    b'{"max_repair_rounds":3}', b'{"verbose":"false"}', b'[]']:
            with self.assertRaises(ValueError):
                parse_profile(raw)

    def test_cli_no_persistence(self):
        with patch.dict("os.environ", HOME=str(self.profile.parent),
                        USERPROFILE=str(self.profile.parent)):
            result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/master7.py"),
                                     "--explain", "--agent-json"], cwd=self.profile.parent,
                                    input=b'{"style":"minimal"}', capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["settings"]["style"], "minimal")
        self.assertFalse(self.profile.exists())
