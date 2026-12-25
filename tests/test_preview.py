"""English preview parity and provenance checks using only invented examples."""

from pathlib import Path
from copy import deepcopy
import unittest
from omep_dictionary import catalog

ROOT = Path(__file__).resolve().parents[1]


class TestPreview(unittest.TestCase):
    def test_english_pages(self):
        en = catalog()
        files = {
            f.stem for f in (ROOT / "dictionary").glob("*.md") if f.name != "README.md"
        }
        self.assertEqual(files, {k.replace("_", "-") for k in en["terms"]})
        page = (ROOT / "dictionary.html").read_text()
        self.assertNotIn("@@ENGINE@@", page)
        self.assertIn((ROOT / "js/core.mjs").read_text(), page)
        for k, r in en["terms"].items():
            body = (ROOT / "dictionary" / (k.replace("_", "-") + ".md")).read_text()
            self.assertIn(r["definition"], body)
            self.assertIn(r["definition"], page)
            self.assertIn("demo:" + k, body)
        readme = (ROOT / "README.md").read_text()
        for key in ["asthma", "knee", "insulin"]:
            self.assertIn(en["terms"][key]["definition"], readme)
        self.assertLess(
            readme.index("Try the English dictionary"),
            readme.index("Start with English"),
        )
