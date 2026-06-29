"""Dice rolling, tallying and ASCII histogram helpers."""

import json
import random

DEFAULT_WIDTH = 40
MIN_SIDES = 2
MAX_SIDES = 1000
MAX_DICE = 100


class DiceError(ValueError):
    """Raised when a dice expression or a roll request is not usable."""


def parse_spec(spec):
    """Parse ``3d6`` style expressions into a ``(count, sides)`` tuple."""
    text = str(spec).strip().lower()
    if "d" not in text:
        raise DiceError("missing 'd' in expression: %s" % spec)
    left, _, right = text.partition("d")
    left = left or "1"
    if not left.isdigit() or not right.isdigit():
        raise DiceError("expression must look like 3d6: %s" % spec)
    count = int(left)
    sides = int(right)
    if not 1 <= count <= MAX_DICE:
        raise DiceError("dice count must be between 1 and %d" % MAX_DICE)
    if not MIN_SIDES <= sides <= MAX_SIDES:
        raise DiceError("sides must be between %d and %d" % (MIN_SIDES, MAX_SIDES))
    return count, sides


def roll_once(rng, count, sides):
    """Roll ``count`` dice with ``sides`` faces and return the total."""
    return sum(rng.randint(1, sides) for _ in range(count))


def roll_many(count, sides, rolls, seed=None):
    """Return ``rolls`` totals produced by a generator seeded with ``seed``."""
    if rolls < 1:
        raise DiceError("rolls must be at least 1")
    rng = random.Random(seed)
    return [roll_once(rng, count, sides) for _ in range(rolls)]


def tally(totals):
    """Count how often each total appears, sorted by face value."""
    counts = {}
    for value in totals:
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def summarize(totals):
    """Return min, max, mean and median for a non-empty list of totals."""
    if not totals:
        raise DiceError("cannot summarize an empty roll set")
    ordered = sorted(totals)
    size = len(ordered)
    middle = size // 2
    if size % 2:
        median = float(ordered[middle])
    else:
        median = (ordered[middle - 1] + ordered[middle]) / 2.0
    return {
        "rolls": size,
        "min": ordered[0],
        "max": ordered[-1],
        "mean": round(sum(ordered) / size, 3),
        "median": round(median, 1),
    }


def render_histogram(counts, width=DEFAULT_WIDTH):
    """Render one text bar per face value, scaled to the tallest bar."""
    if not counts:
        return "(no rolls)"
    peak = max(counts.values())
    lines = []
    for value in sorted(counts):
        hits = counts[value]
        bar = "#" * max(1, int(round(hits / peak * width)))
        lines.append("%3d | %-*s %d" % (value, width, bar, hits))
    return "\n".join(lines)


def build_report(spec, totals):
    """Build the JSON-ready report used by the CLI."""
    return {"spec": spec, "summary": summarize(totals), "counts": tally(totals)}


def report_json(spec, totals):
    """Serialize a report with stable key order and two-space indent."""
    return json.dumps(build_report(spec, totals), sort_keys=True, indent=2)
