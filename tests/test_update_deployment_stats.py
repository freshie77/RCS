"""Synthetic, isolated tests: never read a deployment database."""
from datetime import date
import importlib.util
from pathlib import Path
import sqlite3
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "stats", Path(__file__).resolve().parents[1] / "tools" / "update_deployment_stats.py"
)
stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stats)


class StatisticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "test.db"
        rows = [
            ("2026-01-01 01:10:00", "recognize:reject", None),
            ("2026-01-01 01:11:00", "recognize:pass", ""),
            ("2026-01-02 01:10:00", "lookup:unknown", "private-id-A"),
            ("2026-01-02 01:10:01", "recognize:empty", "private-id-A"),
            ("2026-01-02 01:10:02", "recognize:reject", "private-id-A"),
            ("2026-01-02 01:11:00", "lookup:trusted", "private-id-B"),
            ("2026-01-02 01:12:00", "lookup:blocked", "private-id-C"),
            ("2026-01-02 01:13:00", "recognize:pass", "private-id-D"),
            ("2026-01-02 01:14:00", "recognize:error:private-detail", "private-id-E"),
            ("2026-01-02 01:15:00", "recognize:empty", "private-id-F"),
            ("2026-01-02 01:15:01", "recognize:empty", "private-id-F"),
            ("2026-01-02 01:16:00", "recognize:pass", "private-id-G"),
            ("2026-01-02 01:16:01", "recognize:reject", "private-id-G"),
            ("2026-01-02 01:17:00", "private-unrecognized-action", "private-id-H"),
        ]
        with sqlite3.connect(self.db) as conn:
            conn.execute("CREATE TABLE call_log (ts TEXT, action TEXT, call_id TEXT, number TEXT, transcript TEXT)")
            conn.executemany("INSERT INTO call_log VALUES (?, ?, ?, 'private-number', 'private-transcript')", rows)

    def test_aggregate_and_privacy(self):
        original = self.db.read_bytes()
        summary = stats.summarize(self.db)
        self.assertEqual(summary["total"], 14)
        self.assertEqual(summary["legacy"], 2)
        self.assertEqual(summary["identified"], 12)
        self.assertEqual(summary["events"]["rejected"], 3)
        self.assertEqual(summary["events"]["passed"], 3)
        self.assertEqual(summary["events"]["empty"], 3)
        self.assertEqual(summary["calls"], {
            "rejected": 1, "trusted": 1, "blocked": 1, "passed": 1,
            "error": 1, "undecided": 2, "multiple": 1,
        })
        self.assertEqual(summary["identified_start"], "2026-01-02")
        rendered = stats.render(summary, date(2026, 1, 3))
        self.assertIn("**8 distinct call IDs**", rendered)
        self.assertNotIn("private-", rendered)
        self.assertNotIn("01:10", rendered)
        self.assertEqual(self.db.read_bytes(), original)

    def test_markers_preserve_other_content_and_are_idempotent(self):
        summary = stats.summarize(self.db)
        initial = "Opening\n" + stats.BEGIN + "\nplaceholder\n" + stats.END + "\nClosing\n"
        first = stats.update(initial, summary, date(2026, 1, 3))
        self.assertTrue(first.startswith("Opening\n"))
        self.assertTrue(first.endswith("\nClosing\n"))
        self.assertEqual(first, stats.update(first, summary, date(2026, 1, 3)))
        self.assertNotEqual(first, stats.update(first, summary, date(2026, 1, 4)))
        with self.assertRaises(ValueError):
            stats.update(initial + stats.BEGIN, summary, date(2026, 1, 3))
        with self.assertRaises(ValueError):
            stats.update("missing markers", summary, date(2026, 1, 3))
        with self.assertRaises(ValueError):
            stats.update(stats.END + stats.BEGIN, summary, date(2026, 1, 3))

    def test_decreased_totals_rejected(self):
        summary = stats.summarize(self.db)
        initial = stats.render(summary, date(2026, 1, 3))
        smaller = dict(summary, total=13)
        with self.assertRaisesRegex(ValueError, "decreased"):
            stats.update(initial, smaller, date(2026, 1, 4))

    def test_empty_or_invalid_log_rejected(self):
        with sqlite3.connect(self.db) as conn:
            conn.execute("DELETE FROM call_log")
        with self.assertRaisesRegex(ValueError, "Empty"):
            stats.summarize(self.db)
        with sqlite3.connect(self.db) as conn:
            conn.execute("INSERT INTO call_log VALUES ('invalid', 'lookup:unknown', NULL, '', '')")
        with self.assertRaisesRegex(ValueError, "invalid date"):
            stats.summarize(self.db)

    def test_legacy_only(self):
        with sqlite3.connect(self.db) as conn:
            conn.execute("DELETE FROM call_log WHERE call_id IS NOT NULL AND TRIM(call_id) <> ''")
        summary = stats.summarize(self.db)
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["calls"], {})
        self.assertIn("No per-call identifiers", stats.render(summary, date(2026, 1, 3)))


if __name__ == "__main__":
    unittest.main()
