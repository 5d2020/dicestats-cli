"""dicestats: seeded dice simulation with an ASCII histogram."""

from dicestats.core import DiceError, parse_spec, render_histogram, roll_many, summarize, tally

__all__ = ["DiceError", "parse_spec", "render_histogram", "roll_many", "summarize", "tally"]
