import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from dicestats.cli import main


class CliTest(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_seeded_run_prints_summary(self):
        code, out, _ = self.run_cli(["3d6", "--rolls", "200", "--seed", "7"])
        self.assertEqual(code, 0)
        self.assertIn("rolls=200", out)

    def test_bad_expression_exits_two(self):
        code, _, err = self.run_cli(["6", "--rolls", "10"])
        self.assertEqual(code, 2)
        self.assertIn("missing", err)

    def test_zero_rolls_exits_two(self):
        code, _, _ = self.run_cli(["2d6", "--rolls", "0"])
        self.assertEqual(code, 2)

    def test_json_and_db_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            json_path = base / "report.json"
            db_path = base / "sessions.db"
            code, _, _ = self.run_cli(
                ["2d6", "--rolls", "100", "--seed", "3", "--json", str(json_path), "--db", str(db_path)]
            )
            self.assertEqual(code, 0)
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["rolls"], 100)
            connection = sqlite3.connect(db_path)
            try:
                rows = connection.execute("SELECT spec, rolls FROM sessions").fetchall()
            finally:
                connection.close()
            self.assertEqual(rows, [("2d6", 100)])
