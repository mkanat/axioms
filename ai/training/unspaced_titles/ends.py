"""Measure the mobility of the two ends of a proposed name in other openings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.boundaries.run import Boundary, Positions
from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.run import OUT, SOURCE, letters_only, sample
from ai.training.unspaced_titles.score import letters, predictions

if TYPE_CHECKING:
    from collections.abc import Iterable

WIDTH = 16


def bit(char: str) -> int:
    """Each distinct neighboring letter contributes once."""
    return 1 << (ord(char) - ord("a"))


def collect(
    names: set[str], rows: Iterable[str]
) -> tuple[dict[str, int], dict[str, int]]:
    """Count possible followers of prefixes and predecessors of suffixes."""
    left: dict[str, int] = {}
    right: dict[str, int] = {}
    for name in names:
        for i in range(2, min(len(name) - 2, WIDTH) + 1):
            left[name[:i]] = 0
            right[name[-i:]] = 0
    for row in rows:
        stop = min(len(row), WIDTH + 1)
        for i in range(2, stop):
            before = row[:i]
            if before not in left:
                break
            left[before] |= bit(row[i])
        for i in range(2, stop):
            after = row[-i:]
            if after not in right:
                break
            right[after] |= bit(row[-i - 1])
    return left, right


def strongest(
    name: str, left: dict[str, int], right: dict[str, int]
) -> tuple[int, int]:
    """Look for a cut supported on both sides, excluding this continuation."""
    best = (0, 0, 0)
    for i in range(max(2, len(name) - WIDTH), min(WIDTH, len(name) - 2) + 1):
        a = (left[name[:i]] & ~bit(name[i])).bit_count()
        b = (right[name[i:]] & ~bit(name[i - 1])).bit_count()
        best = max(best, (min(a, b), a + b, -i))
    return best[0], -best[2]


def main() -> None:
    """Use the same four learned strings for the training names as for evaluation."""
    rule = Boundary.from_table(Positions.observe(sample(SOURCE / "train.txt")))
    queries = {
        letters(row["raw"])
        for part in ("dev", "test")
        for row in predictions(part, "inferred")
        if 4 <= len(letters(row["raw"])) <= 2 * WIDTH
    }
    with (RAW / "train.letters").open(encoding="ascii") as stream:
        rows = (
            letters_only(line.rstrip("\n").lower(), rule.opener, rule.markers)
            for line in stream
        )
        left, right = collect(queries, rows)
    print(len(queries), "names", len(left), "beginnings", len(right), "endings")
    with (OUT / "ends.tsv").open("w", encoding="ascii") as output:
        for item in sorted(queries):
            print(item, *strongest(item, left, right), sep="\t", file=output)


if __name__ == "__main__":
    main()
