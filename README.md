# dicestats-cli

Rolling the same dice twice should give the same histogram, and that is the whole
point of this tool. `dicestats` takes an expression such as `3d6`, rolls it a few
thousand times with a fixed seed and prints the result as text bars.

## Why

Tabletop probability questions are easier to answer with a picture than with a
formula. The seed makes every run repeatable, so two people can compare output.

## What it does

- Accepts `NdM` expressions, with `d6` read as `1d6`
- Seeds `random.Random` so a run can be replayed exactly
- Prints one bar per total, scaled to the most common total
- Writes a JSON report with `--json` (counts plus min/max/mean/median)
- Appends the session to a sqlite file with `--db`

## Usage

python -m dicestats.cli 3d6 --rolls 1000 --seed 7

```
  3 | 1
  4 | 5
  5 | 12
...
 18 | 2
rolls=1000 min=3 max=18 mean=10.480 median=10.5
```

## Edge cases

- `--rolls 0` and negative counts exit with code 2
- `4x6` or `d` alone print an error to stderr and exit with code 2
- Face values with no hits are skipped, not drawn as empty bars

## Caveats

The histogram is scaled to the tallest bar, so comparing two different roll
counts by eye is misleading. Compare the printed counts instead.

## Tests

python -m unittest discover -s tests
