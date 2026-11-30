import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/intelligent-model-router/scripts/feedback.py"


class LocalFeedbackTests(unittest.TestCase):
    def test_readonly_summary_and_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "feedback #1.sqlite"
            def run(*args):
                return subprocess.run([sys.executable, str(SCRIPT), "--db", str(db), *args],
                                      capture_output=True, text=True)

            self.assertNotEqual(run("summary").returncode, 0)
            self.assertFalse(db.exists())
            def add(attempt, outcome):
                return run("record", "--attempt", attempt, "--model", "fixture/a", "--outcome", outcome)

            self.assertEqual(add("one", "accepted").returncode, 0)
            self.assertEqual(add("one", "accepted").returncode, 0)
            self.assertNotEqual(add("one", "rejected").returncode, 0)
            self.assertEqual(add("two", "rejected").returncode, 0)
            self.assertEqual(json.loads(run("summary").stdout),
                             [{"model": "fixture/a", "attempts": 2, "accepted": 1, "rejected": 1}])
