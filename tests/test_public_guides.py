"""Keep the public guide, interactive preview and plugin catalog aligned."""
from pathlib import Path
import json
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class PublicGuides(unittest.TestCase):
    def test_catalog_links(self):
        products = {p.name for p in (ROOT / "assets/integrations").iterdir()}
        self.assertEqual(len(products), 21)
        for path in ["PLUGINS.md", "plugins.html", "docs/commercial.md"]:
            text = (ROOT / path).read_text()
            for asset in products:
                self.assertIn("assets/integrations/" + asset, text)
                self.assertIn("https://medcodeboss.com/plugins/#" + Path(asset).stem, text)
        rows = re.findall(r"^\| ([a-z]{2}) \|", (ROOT / "docs/plugins.md").read_text(), re.M)
        self.assertEqual(len(rows), 18)
        self.assertEqual(len(set(rows)), 18)
        for page in ["PLUGINS.md", "plugins.html"]:
            for folder in ROOT.glob("english-*/plugin.json"):
                self.assertIn(folder.parent.name + "/", (ROOT / page).read_text())

    def test_dictionary_diagram(self):
        vocab = json.loads((ROOT / "omep_dictionary/packs/en.json").read_bytes())
        graphic = ET.parse(ROOT / "assets/readme/semantic-system.svg")
        text = " ".join(graphic.getroot().itertext())
        for key, title in vocab["categories"].items():
            self.assertIn(key, text)
            self.assertIn(title, text)
        self.assertIn("Unreviewed", text)
        self.assertIn("semantic-system.svg", (ROOT / "README.md").read_text())

    def test_credit_and_links(self):
        for name in ("README.md", "index.html", "plugins.html", "PLUGINS.md",
                     "rdactor/index.html", "rdactor/README.md"):
            text = (ROOT / name).read_text()
            self.assertIn("© 2026 Carl B. Brock, BrockStar Media Corp.", text)
            for link in re.findall(r'<(?:img|source) [^>]*?src(?:set)?="([^"]+)"', text):
                if not link.startswith("data:"):
                    self.assertTrue((ROOT / name).parent.joinpath(link).is_file(), link)
