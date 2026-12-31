"""Print descriptive positions and identify which exact constraints exclude lines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .columns import Column
from .data import END, PANELS, SOURCE, START, Text, divide, lines
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Records, Rows
    from .score import Values

# Selected for illustration after inspecting the original positions.
INSIDE = (
    (START, "q"),
    ("q", "o"),
    ("c", "h"),
    ("h", "e"),
    ("i", "n"),
    ("n", END),
    ("m", END),
    ("y", END),
)
CONTACTS = {
    1: (
        ("y", "q"),
        ("r", "a"),
        ("n", "c"),
        ("n", "q"),
        (START, "c"),
        (START, "p"),
        (START, "y"),
        ("m", END),
    ),
    2: (
        ("dy", "qo"),
        ("ey", "qo"),
        ("in", "qo"),
        ("in", "ch"),
        ("or", "ai"),
        ("am", END),
        ("ey", END),
        (START, "ch"),
    ),
}


def positions(records: Records) -> Iterator[Values]:
    """Count real placements and all positions available within a word or a line."""
    rows = lines(records)
    spells = [pieces(w) for r in rows for w in r]
    for name, words, width, keys in (
        ("signs", spells, 0, INSIDE),
        ("one", rows, 1, CONTACTS[1]),
        ("two", rows, 2, CONTACTS[2]),
    ):
        col = Column(words, width)
        before: Counter[str] = Counter()
        after: Counter[str] = Counter()
        for (x, y), n in col.seen.items():
            before[x] += n
            after[y] += n
        for x, y in keys:
            yield (
                name,
                x,
                y,
                col.seen[(x, y)],
                before[x],
                after[y],
                f"{col.expected[(x, y)] / col.unit:.6f}",
            )


def reasons(text: Text, row: Line, matrix: Matrix) -> dict[str, bool]:
    """Separate vocabulary availability, contacts, endpoint distances and all origins."""
    known = all(w in text.words for w in row)
    pairs = all(p in text.pairs for p in pairwise(row))
    ends = row[0] in text.begins and row[-1] in text.ends
    slots = all(
        (i, w) in text.before and (len(row) - 1 - i, w) in text.after
        for i, w in enumerate(row)
    )
    full = matrix.accepts(row)
    return {
        "all": True,
        "vocabulary": known,
        "contacts": pairs,
        "contacts-ends": pairs and ends,
        "contacts-slots": pairs and slots,
        "all-positions": full,
        "slots": slots,
        "vocabulary-ends": known and ends,
        "partial-positions": all(
            y in matrix.at.get((x, j - i), set())
            for i, x in enumerate(row)
            for j, y in enumerate(row)
            if i < j
        ),
    }


def funnel(training: Rows, test: Rows) -> Iterator[Values]:
    """Report marginal and cumulative losses at each step."""
    text = Text(training)
    matrix = Matrix(training)
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for row in set(test) - set(training):
        if len(row) >= 3:
            for key, ok in reasons(text, row, matrix).items():
                counts[key]["all"] += int(ok)
                if len(row) >= 8:
                    counts[key]["long"] += int(ok)
    for key, c in sorted(counts.items()):
        yield (key, c["all"], c["long"])


def main() -> None:
    """Use the primary folds as disjoint sets of descriptive observations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    profiles: list[Values] = []
    obstacles: list[Values] = []
    for panel in PANELS:
        train, held = divide(args.source, panel)
        for name, records in (("all", held), ("clear", [r for r in held if r.clear])):
            profiles.extend((panel, name, *v) for v in positions(records))
        obstacles.extend((panel, *v) for v in funnel(lines(train), lines(held)))
    save(
        args.out / "profile.tsv",
        "panel group level left right adjacent left_total right_total expected",
        profiles,
    )
    save(args.out / "funnel.tsv", "panel condition lines eight_plus", obstacles)


if __name__ == "__main__":
    main()
