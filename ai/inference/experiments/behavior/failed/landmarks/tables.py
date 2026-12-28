"""Change the axes of four frozen input tables, with no transformer in the test."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import batched
from pathlib import Path

from ai.inference.experiments.behavior.failed.landmarks.projection import (
    Observer,
    locate,
)
from ai.inference.experiments.behavior.failed.senses.triple import CUES
from ai.inference.experiments.compression.tokens.experiment import checkpoint
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import (
    distances,
    integer_rows,
    mismatches,
    remove_columns,
)


def double_turn(row: list[int]) -> list[int]:
    """Return twice the orthogonal image, keeping the computation integral."""
    out = []
    for a, b, c, d in batched(row, 4):
        out.extend((a + b + c + d, a - b + c - d, a + b - c - d, a - b - c + d))
    return out


def compare(directory: Path) -> None:
    """Check all distances and count deletions preserving all 1,365 answers."""
    table, _ = checkpoint(directory)
    initial = integer_rows(rows(table))
    rotated = [double_turn(row) for row in initial]
    before, after = distances(initial), distances(rotated)
    if after != [4 * d for d in before] or mismatches(len(initial), before, after):
        raise AssertionError("The block rotation changed a distance")
    first, second = (remove_columns(t, trials=1) for t in (initial, rotated))
    if set(first.basis.facts) != set(second.basis.facts):
        raise AssertionError("The Necessary answers changed")
    print(
        directory.name,
        len(first.basis.facts),
        "premises, safe single deletions",
        len(first.single),
        len(second.single),
        "common indices",
        len(set(first.single).intersection(second.single)),
    )


def _add(a: list[int], b: list[int]) -> list[int]:
    return [p + q for p, q in zip(a, b, strict=True)]


def _choices(x: list[int], shore: list[int], lender: list[int]) -> tuple[int, ...]:
    # Anchor, shore, lender. Compare shore vs lender first, then anchor vs other.
    a, b, c = distances([x, shore, lender])
    return ((a > b) - (a < b), (a > c) - (a < c), (b > c) - (b < c))


def _conditions(
    table: dict[str, list[int]], cue: list[int]
) -> dict[str, tuple[int, ...]]:
    bank, shore, lender, item = (table[w] for w in ("bank", "shore", "lender", "item"))
    neutral = [(p + q) // 2 for p, q in zip(shore, lender, strict=True)]
    left, right = _add(shore, shore), _add(lender, lender)
    return {
        "bank alone": _choices(bank, shore, lender),
        "same cue on all": _choices(*[_add(x, cue) for x in (bank, shore, lender)]),
        "cue alone": _choices(cue, shore, lender),
        "bank with cue": _choices(_add(bank, cue), left, right),
        "item with cue": _choices(_add(item, cue), left, right),
        "midpoint with cue": _choices(_add(neutral, cue), left, right),
    }


def context(directory: Path) -> None:
    """Compare a Collection interpretation with the ten measured bank triples."""
    endings = [text.split()[-1] for pair in CUES for text in pair]
    words = tuple(dict.fromkeys(("bank", "shore", "lender", "item", *endings)))
    vectors, _ = checkpoint(directory, words)
    # Twice the exact integer coordinates permit an integral neutral midpoint.
    table = {
        word: [2 * v for v in row]
        for word, row in zip(words, integer_rows(rows(vectors)), strict=True)
    }
    observers = {
        label: Observer(row, table["shore"], table["lender"])
        for label, row in table.items()
        if label not in {"shore", "lender"}
    }
    positions = {label: locate(o.ask) for label, o in observers.items()}
    matches: Counter[str] = Counter()
    anchors: Counter[str] = Counter()
    for i, label in enumerate(endings):
        # Both wordings gave this same triple in senses/triple.py.
        expected = (1 if i % 2 == 0 else -1, -1, -1)
        results = _conditions(table, table[label])
        if (
            positions["bank"].join(positions[label]).choice()
            != results["bank with cue"][0]
        ):
            raise AssertionError(
                "A withheld Collection answer disagreed with its inferred sign"
            )
        for name, choices in results.items():
            anchors[name] += choices[0] == expected[0]
            matches[name] += sum(a == b for a, b in zip(choices, expected, strict=True))
    for label, o in observers.items():
        print(label, "signed position", f"{float(2 * o.exact() - 1):.5f}")
    for name in matches:
        print(
            name,
            anchors[name],
            "out of 10 anchor choices,",
            matches[name],
            "out of 30 total",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.directories:
        compare(path)
        if path.name == "pythia":
            context(path)
