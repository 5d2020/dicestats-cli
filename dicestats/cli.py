"""argparse based command line interface for dicestats."""

import argparse
import sqlite3
import sys
from pathlib import Path

from dicestats.core import DiceError, parse_spec, render_histogram, report_json, roll_many, summarize, tally

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spec TEXT NOT NULL,
    rolls INTEGER NOT NULL,
    mean REAL NOT NULL
)
"""


def build_parser():
    parser = argparse.ArgumentParser(prog="dicestats", description="Roll dice and print an ASCII histogram.")
    parser.add_argument("spec", help="dice expression, for example 3d6")
    parser.add_argument("--rolls", type=int, default=1000, help="number of rolls (default: 1000)")
    parser.add_argument("--seed", type=int, default=None, help="seed for the random generator")
    parser.add_argument("--json", dest="json_path", type=Path, help="write the report to this JSON file")
    parser.add_argument("--db", dest="db_path", type=Path, help="append the session to this sqlite file")
    return parser


def save_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload + "\n", encoding="utf-8")


def save_session(path, spec, totals):
    summary = summarize(totals)
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        connection.execute(
            "INSERT INTO sessions (spec, rolls, mean) VALUES (?, ?, ?)",
            (spec, summary["rolls"], summary["mean"]),
        )
        connection.commit()
    finally:
        connection.close()


def run(args):
    try:
        count, sides = parse_spec(args.spec)
        totals = roll_many(count, sides, args.rolls, seed=args.seed)
    except DiceError as error:
        print("dicestats: %s" % error, file=sys.stderr)
        return 2
    counts = tally(totals)
    summary = summarize(totals)
    print(render_histogram(counts))
    print(
        "rolls=%d min=%d max=%d mean=%.3f median=%.1f"
        % (summary["rolls"], summary["min"], summary["max"], summary["mean"], summary["median"])
    )
    if args.json_path:
        save_json(args.json_path, report_json(args.spec, totals))
    if args.db_path:
        save_session(args.db_path, args.spec, totals)
    return 0


def main(argv=None):
    return run(build_parser().parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
