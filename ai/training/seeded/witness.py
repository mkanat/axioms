"""Switch one supplied link on and off while keeping all positional evidence fixed."""

from __future__ import annotations

import argparse
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.seeded.run import indirect, load, sign

if TYPE_CHECKING:
    from ai.training.seeded.run import PositionSets, Training


def variants(train: Training, a: str, b: str) -> dict[str, PositionSets]:
    """Merge only selected pairs by storing their two signs in the first member."""
    selected = rest = 0
    for i, group in enumerate(train.groups):
        for j in (0, 2):
            bits = 3 << (8 * i + 2 * j)
            if {group[j], group[j + 1]} == {a, b}:
                selected |= bits
            else:
                rest |= bits
    if not selected:
        raise ValueError("The first probe list does not supply this pair")

    def merge(mask: int) -> PositionSets:
        return {
            w: (row & ~(mask << 2)) | ((row >> 2) & mask)
            for w, row in train.literal.items()
        }

    return {
        "Mass": train.literal,
        "Only": merge(selected),
        "Without": merge(rest),
        "All": merge(selected | rest),
    }


def shared(row: int, other: int) -> Fraction:
    """Use the fraction of the union shared by both words."""
    return Fraction((row & other).bit_count(), (row | other).bit_count() or 1)


def explain(train: Training, query: list[str]) -> None:
    """Show total votes and the individual changes caused by adding one pair."""
    a, b, p, x, q, y = query
    if len({p, x, q, y}) != 4 or any(w not in train.literal for w in query[2:]):
        raise ValueError("Supply four distinct eligible nonseed words")
    if {x, y} & (train.after[p] | train.after[q]):
        raise ValueError("At least one of the four assignments is already witnessed")
    changes = variants(train, a, b)
    print(a, b, "net preference for", x, "over", y, "after", p, "and", q)
    for rule, rows in changes.items():
        vote = indirect(train, rows, rows)
        left, n = vote(p, x, y)
        right, m = vote(q, x, y)
        print(
            rule,
            f"{left}/{n}",
            f"{right}/{m}",
            "margin sign",
            sign(left * m - right * n),
        )
    for origin in (p, q):
        for z in sorted(train.after[origin]):
            before, after = [
                (shared(r[z], r[x]), shared(r[z], r[y]))
                for r in (train.literal, changes["Only"])
            ]
            if sign((before[0] - before[1]).numerator) == sign(
                (after[0] - after[1]).numerator
            ):
                continue
            print(origin, z, "Mass", *before, "Only", *after)
            for seed in (a, b):
                for w in (z, x, y):
                    if (w, -1) in train.seeds[seed]:
                        print(" ", seed, w)
                    if (w, 1) in train.seeds[seed]:
                        print(" ", w, seed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki"])
    parser.add_argument(
        "--show",
        nargs=6,
        action="append",
        required=True,
        metavar=("A", "B", "P", "X", "Q", "Y"),
    )
    args = parser.parse_args()
    table = load(args.corpus)
    for example in args.show:
        explain(table, example)
