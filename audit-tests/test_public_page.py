# SPDX-License-Identifier: MIT
"""Offline checks of the actual public HTML, not a deployment assertion."""
from __future__ import annotations
import base64
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import unittest

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.scripts = [], [], []
        self.data_scripts = {}
        self.csp = ''
        self.in_script = False
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'a': self.links.append(a.get('href', ''))
        if tag == 'meta' and a.get('http-equiv', '').lower() == 'content-security-policy': self.csp = a.get('content', '')
        if tag == 'script':
            self.in_script = True
            self.script_id = a.get('id')
            self.scripts.append('')
    def handle_endtag(self, tag):
        if tag == 'script':
            if self.script_id:
                self.data_scripts[self.script_id] = self.scripts[-1]
            self.in_script = False
    def handle_data(self, data):
        if self.in_script: self.scripts[-1] += data

class PublicPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8')
        cls.page = Page(cls.text)
        cls.external_links = {link for link in cls.page.links if link.startswith("https://")}
    def test_current_research_is_reachable(self):
        base = 'https://github.com/KingStephan18/research-portfolio/blob/main/'
        self.assertIn(base + 'security-research/README.md', self.external_links)
        self.assertIn(base + 'maintainer-security/README.md', self.external_links)
    def test_footer_version_is_current(self):
        self.assertNotIn('Portfolio edition 03', self.text)
        self.assertIn('Portfolio edition 4.2', self.text)
    def test_archive_payloads_match_the_frozen_edition(self):
        payloads = [href for href in self.page.links if href.startswith("data:")]
        self.assertEqual(len(payloads), 16)
        digest = hashlib.sha256("\n".join(sorted(payloads)).encode("ascii")).hexdigest()
        self.assertEqual(digest, "f3e77a5581e8e58ebe557a566fe60586b0f3b8b8248e6a0d2553ee759d3e354b")

    def test_examples_are_synchronized_with_the_ledger(self):
        root = Path(__file__).resolve().parents[1]
        for script_id, filename in (("demo-data", "claims.json"), ("demo-results", "results.json")):
            with self.subTest(script=script_id):
                expected = json.loads((root / "evidence-ledger" / filename).read_text(encoding="utf-8"))
                self.assertEqual(json.loads(self.page.data_scripts[script_id]), expected)

    def test_technical_links_and_reporting_routes(self):
        base = "https://github.com/KingStephan18/research-portfolio/blob/main/"
        for path in ["permission-boundary/README.md", "evidence-ledger/README.md",
                     "skills/evidence-led-research/SKILL.md", "VALIDATION.md", "LICENSING.md",
                     "ACCESSIBILITY.md", "SECURITY.md"]:
            with self.subTest(path=path):
                self.assertIn(base + path, self.external_links)
                self.assertTrue((Path(__file__).resolve().parents[1] / path).is_file())

    def test_inline_script_allowlist_is_exact(self):
        policies = {part.split()[0]: part.split()[1:] for part in self.page.csp.split(";") if part.strip()}
        self.assertEqual(policies["default-src"], ["'none'"])
        expected = ["'sha256-" + base64.b64encode(hashlib.sha256(text.encode()).digest()).decode() + "'"
                    for text in self.page.scripts]
        self.assertCountEqual(policies["script-src"], expected)

    def test_fragment_links_and_ids(self):
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))
        for href in self.page.links:
            if href.startswith('#') and len(href) > 1: self.assertIn(href[1:], self.page.ids)
    def test_inline_scripts_match_csp(self):
        self.assertTrue(self.page.scripts)
        for text in self.page.scripts:
            digest = base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()
            self.assertIn("'sha256-" + digest + "'", self.page.csp)

if __name__ == '__main__':
    unittest.main()
