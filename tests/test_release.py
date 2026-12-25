"""Check the release contract without fetching external resources."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]


class Release(unittest.TestCase):
    def test_internal_links(self):
        for path in ROOT.rglob('*.md'):
            if {'dist','build','node_modules','.venv','.git'} & set(path.relative_to(ROOT).parts):
                continue
            for link in re.findall(r'\]\(([^)\s]+)\)',path.read_text()):
                local=unquote(link.partition('#')[0])
                if not local or '://' in local or local.startswith('mailto:'):
                    continue
                f=(path.parent/local).resolve()
                self.assertTrue(f.is_relative_to(ROOT) and f.exists(),(path,local))

    def test_citation_and_credits(self):
        folder=ROOT/'english-medical-library'
        sources=json.loads((folder/'sources.json').read_bytes())
        notice=(folder/'ATTRIBUTION.md').read_text()
        self.assertEqual(len(sources),12)
        for k,v in sources.items():
            for word in [k,v['authority'],v['terms'],v['licenseURL'],v['release']]:
                self.assertIn(word,notice)
        self.assertEqual(sum(x['count'] for x in sources.values()),574120)
        for f in ['README.md','README.zh-CN.md','CHANGELOG.md','english-medical-library/README.md']:
            text=(ROOT/f).read_text()
            for count in ('574,120',):
                self.assertRegex(text,rf'(?<!\d){count}(?!\d)')
            self.assertNotIn('21-ID edition',text)
        self.assertIn('version: "0.1.0"',(ROOT/'CITATION.cff').read_text())

    def test_publisher_file_allowlist(self):
        folder=ROOT/'english-medical-library'
        approved={'ATTRIBUTION.md','README.md','sources.json'}
        for meta in json.loads((folder/'sources.json').read_bytes()).values():
            approved.add(meta['file']+'.gz')
        files={f.relative_to(folder).as_posix() for f in folder.rglob('*') if f.is_file()}
        self.assertEqual(files,approved)

    def test_integration_links(self):
        guide=(ROOT/'docs/commercial.md').read_text()
        products=re.findall(r'https://medcodeboss.com/plugins/#([a-z0-9-]+)',guide)
        self.assertEqual(len(set(products)),21)

    def test_catalog_and_packs(self):
        sdk=ROOT/'omep_dictionary/packs'
        self.assertEqual(len(json.loads((sdk/'en.json').read_bytes())['terms']),29)
        self.assertEqual(len(json.loads((sdk/'index.json').read_bytes())['sha256']),18)
        self.assertTrue(json.loads((ROOT/'package.json').read_bytes())['private'])
        self.assertEqual(len(list((ROOT/'.github/ISSUE_TEMPLATE').glob('*.md'))),6)
