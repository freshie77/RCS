import unittest
from pathlib import Path
from tools.build_site import parse

class WebsiteTests(unittest.TestCase):
    def setUp(self):
        self.raw = Path('README.md').read_text()

    def test_snapshot(self):
        s = parse(self.raw)
        self.assertEqual(sum(s['e']), s['events'])
        self.assertEqual(sum(s['c']), s['calls'])
        self.assertNotIn('transcript', str(s))

    def test_wrong_counts(self):
        with self.assertRaises(ValueError):
            parse(self.raw.replace('events=', 'events=9', 1))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            parse(self.raw + self.raw)
