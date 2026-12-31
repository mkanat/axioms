"""Count correct initial positions by reusing a sealed decision only after exact agreement."""

from __future__ import annotations

import argparse
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import (
    DATA,
    SIMPLE,
    SOURCE,
    Vote,
    load,
    numbers,
    records,
)
from ai.training.recurrence.policy import use

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.recurrence.ledger import Record, Seq

OUT = DATA.parent / "reopen"
CLOSE = DATA.parent / "structure"
NAMES = ("Whole", "Prefer", "Column", "Step", "Raw", "Near")
SIZES = (6, 6, 1, 1, 6, 6)
# The second rule of each pair can add the opening Collection.
PAIRS = ((0, 1), (2, 3), (4, 5))


class Choice(NamedTuple):
    """The immediate proposals to append and first copied offset at each decision."""

    blocks: tuple[Seq, ...]
    offsets: Seq


class Entry(NamedTuple):
    """A cut has the size of its visible input, including the first word."""

    row: int
    cut: int
    left: int
    offsets: Seq
    matched: Seq

    @property
    def used(self) -> bool:
        """Identify movement selected for the six-position Prefer comparison."""
        return self.offsets[0] < 6


def visit(f: Record, m: Record | None, n: Record | None) -> Choice:
    """Reopen after exactly the prescribed number of positions, or stop at End."""
    whole = numbers(f["whole"])
    first = numbers(f["column"])[:1]
    if not m or not n:
        if m or n:
            raise ValueError("Mismatched eligibility")
        return Choice((whole, whole, first, first, whole, whole), (6, 6, 6))
    vote = Vote(*numbers(m["move_vote"]))
    moved, stepped = whole, first
    h, j = 6, 6
    if use(vote):
        h = vote.step
        j = Vote(*numbers(m["step_vote"])).step
        moved = numbers(m["move"])
        stepped = numbers(m["step"])[:1]
    return Choice(
        (whole, moved, first, stepped, numbers(n["raw"]), numbers(n["move"])),
        (h, j, int(n["step"])),
    )


def matched(line: Seq, choices: Sequence[Choice]) -> Iterator[tuple[Seq, Seq]]:
    """Compute the correct prefix length including a correctly issued End."""
    n = len(line) - 1
    if n != len(choices) or line[n] != 0 or 0 in line[:n]:
        raise ValueError("Require all nonempty prefixes and a final End")
    counts = [[0] * len(NAMES) for _ in range(n + 1)]
    for q in range(n, 0, -1):
        for i, block in enumerate(choices[q - 1].blocks):
            if not block:
                continue
            size = len(block)
            if line[q : q + size] == block:
                counts[q][i] = size + (counts[q + size][i] if block[-1] else 0)
            else:
                for j, word in enumerate(block):
                    if line[q + j] != word:
                        counts[q][i] = j
                        break
    for q, choice in enumerate(choices, 1):
        yield choice.offsets, tuple(counts[q])


def sites(split: str) -> Iterator[tuple[int, Seq, list[Choice]]]:
    """Zip all nonempty openings with the smaller set that can move X."""
    both = zip(
        records(DATA / f"{split}.tsv"),
        records(CLOSE / f"{split}.nearest"),
        strict=True,
    )
    item = next(both, None)
    all_sites = records(SIMPLE / f"{split}.all.tsv")
    v = load(split)
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for row, raw in enumerate(source):
            line = (*v.encode(raw), 0)
            choices = []
            for q in range(1, len(line)):
                f = next(all_sites)
                if (row, q) != (int(f["row"]), int(f["cut"])):
                    raise ValueError("Nonconsecutive requests")
                if item and (row, q) == (int(item[0]["row"]), int(item[0]["cut"])):
                    if (row, q) != (int(item[1]["row"]), int(item[1]["cut"])):
                        raise ValueError("Mismatched nearest observation")
                    choices.append(visit(f, *item))
                    item = next(both, None)
                else:
                    choices.append(visit(f, None, None))
            yield row, line, choices
    if item or next(all_sites, None):
        raise ValueError("Unused forecasts")


def run(split: str) -> None:
    """Record only identifiers, offsets and agreement lengths for each cut."""
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / f"{split}.chain").open("w", encoding="ascii") as f:
        for row, line, choices in sites(split):
            for q, (offsets, hits) in enumerate(matched(line, choices), 1):
                print(row, q, len(line) - 1 - q, *offsets, *hits, file=f)


def parse(s: str) -> Entry:
    """Read the compact result for one opening."""
    i = numbers(s)
    return Entry(i[0], i[1], i[2], i[3:6], i[6:])


def pages(split: str) -> Iterator[list[Entry]]:
    """Keep a page together for paired counts."""
    with (OUT / f"{split}.chain").open(encoding="ascii") as f:
        for row, group in groupby(map(parse, f), key=lambda e: e.row):
            entries = list(group)
            if entries[0].left + 1 != len(entries) or entries[0].row != row:
                raise ValueError("Missing cuts")
            yield entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
