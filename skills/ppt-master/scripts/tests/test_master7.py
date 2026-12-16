import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from master7 import preferences, ROOT
from resequence import reorder


class PersonalWorkflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / "deck"
        self.out = self.src.with_name("revision")
        (self.src / "svg_output").mkdir(parents=True)
        (self.src / "notes").mkdir()
        for stem in ("01_a", "02_b", "03_c"):
            (self.src / "svg_output" / (stem + ".svg")).write_text(
                '<svg><text id="page-number">01</text><a href="#slide-2"/></svg>')
        (self.src / "notes/total.md").write_text("# 01_a\nA\n\n# 02_b\nB\n\n# 03_c\nC\n")
        (self.src / "animations.json").write_text(json.dumps(
            {"slides": {"02_b": {"morph": {"from": "01_a", "pairs": {}}}}}))

    def test_sync(self):
        reorder(self.src, self.out, [3, 1, 2])
        page = (self.out / "svg_output/02_a.svg").read_text()
        self.assertIn(">02<", page)
        self.assertIn("#slide-3", page)
        self.assertEqual((self.out / "notes/01_c.md").read_text().strip(), "C")
        self.assertEqual(json.loads((self.out / "animations.json").read_text())
                         ["slides"]["03_b"]["morph"]["from"], "02_a")
        self.assertTrue((self.src / "svg_output/01_a.svg").exists())

    def test_deleted_destination(self):
        with self.assertRaisesRegex(ValueError, "omitted"):
            reorder(self.src, self.out, [1, 3])
        self.assertFalse(self.out.exists())

    def test_morph(self):
        with self.assertRaisesRegex(ValueError, "Morph"):
            reorder(self.src, self.out, [2, 1, 3])
        self.assertFalse(self.out.exists())

    def test_no_overwrite(self):
        self.out.mkdir()
        with self.assertRaises(ValueError):
            reorder(self.src, self.out, [1])

    def test_config(self):
        self.assertLessEqual(preferences()["max_repair_rounds"], 2)
        bad = self.src / "prefs.yaml"
        bad.write_text((ROOT / "preferences.yaml").read_text() + "\nmode: invalid")
        with self.assertRaises(ValueError):
            preferences(bad)
