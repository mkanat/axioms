"""Transfer what follows a different name in the same three-position slot."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import External, prompts
from ai.training.name_endings.forms import OUT, SOURCE, UPPER, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.renew import COMPARISON, agree
from ai.training.name_endings.run import (
    WIDTH,
    WINDOW,
    branch,
    cues,
    draw,
    following,
    matches,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.name_endings.after_name import Query
    from ai.training.name_endings.gaps import Span

METHODS = (
    "raw",
    "any",
    "last",
    "fixed",
    "modal",
    "different",
    "unique",
    "shared",
    "pool",
)


class Entry(NamedTuple):
    """An alternative Collection, its position and its left context."""

    name: Span
    at: int
    row: int
    left: Span
    earlier: frozenset[int]


def aligned(data: External, ending: Span) -> list[Entry]:
    """Align three visible positions, with a capital at the next one."""
    index = data.index
    records = []
    seen: set[int] = set()
    for final in sorted(draw(index.witnesses(ending, 3), data.cap)):
        at = final + 1
        if data.forms[at] != UPPER:
            continue
        row = index.row(at)
        if row in seen:
            continue
        seen.add(row)
        start, stop = index.starts[row : row + 2]
        _, gap, _ = following(index, data.forms, at, stop - 1, data.gaps)
        before = index.text[max(start, at - WINDOW) : at]
        records.append(
            Entry(
                (index.text[at], *gap),
                at,
                row,
                tuple(before[-WIDTH:][::-1]),
                frozenset(before),
            )
        )
    return records


def trail(index: Index, row: int, start: int, width: int) -> Span:
    """Never go beyond one End, even when an assumed name is too long."""
    return tuple(index.text[start : min(start + width, index.starts[row + 1])])


class Proposals:
    """Hold spelling constant while moving the later observed positions."""

    def __init__(self, index: Index, left: Span, name: Span) -> None:
        """Prepare the same relative positions as for the original name."""
        self.index = index
        self.name = name
        self.width = MAX_SIZE + 1 - len(name)
        self.prior = cues(index, left)
        self.left = left[-WIDTH:][::-1]
        self.options: dict[str, list[tuple[Span, int]]] = defaultdict(list)
        self.distinct: set[Span] = set()
        self.rows: set[int] = set()

    def offer(self, record: Entry) -> None:
        """Align the start to count agreements, then resume at the far edge."""
        offset = record.at + len(record.name)
        span = trail(self.index, record.row, offset, self.width)
        score = matches(self.left, record.left)[1] + len(
            self.prior.intersection(record.earlier)
        )
        if record.row not in self.rows:
            self.rows.add(record.row)
            self.options["pool"].append((span, score))
        if record.name == self.name:
            return
        fixed = trail(self.index, record.row, record.at + len(self.name), self.width)
        if fixed:
            self.options["fixed"].append((fixed, score))
        self.options["modal"].append((span, 0))
        self.options["different"].append((span, score))
        if record.name not in self.distinct:
            self.distinct.add(record.name)
            self.options["unique"].append((span, score))
        if record.name[0] == self.name[0] or record.name[-1] == self.name[-1]:
            self.options["shared"].append((span, score))

    def revise(self, base: dict[str, Span]) -> list[Span]:
        """Keep the previous whole-spelling decision if evidence is absent."""
        for method in METHODS[3:]:
            group = self.options[method]
            base[method] = (
                self.name[1:] + branch(group, binary=False) if group else base["any"]
            )
        return [base[m] for m in METHODS]


def queries(
    index: Index, split: str, cap: int
) -> tuple[list[dict[str, Span]], dict[Span, list[tuple[Query, Span]]]]:
    """Re-use the exact agreement rule without consulting held-out text."""
    result = []
    groups: dict[Span, list[tuple[Query, Span]]] = defaultdict(list)
    with (OUT / f"{split}-{cap}.new").open(encoding="utf-8") as earlier:
        for row, (name, query) in zip(earlier, prompts(index, split, cap), strict=True):
            selected = {
                m: tuple(map(int, x.split()))
                for m, x in zip(COMPARISON, row.rstrip("\n").split("\t"), strict=True)
                if m in METHODS
            }
            if agree(name, selected["raw"]):
                groups[query.earlier[-3:]].append((query, name))
            result.append(selected)
    return result, groups


def write(index: Index, forms: Sequence[int], split: str, cap: int) -> None:
    """Write all six-position proposals using just prior output and training."""
    data = External(index, forms, load(index, OUT, 16), cap)
    base, groups = queries(index, split, cap)
    for i, (left, requests) in enumerate(groups.items(), 1):
        others = aligned(data, left)
        for query, name in requests:
            if not others:
                continue
            votes = Proposals(index, query.earlier, name)
            for row in data.rows(name):
                votes.offer(
                    Entry(name, row.at + 1 - len(name), row.row, row.left, row.earlier)
                )
            for item in others:
                votes.offer(item)
            votes.revise(base[query.key])
        if i % 2000 == 0:
            print(i, len(groups), flush=True)
    with (OUT / f"{split}-{cap}.slots").open("w", encoding="utf-8") as stream:
        for record in base:
            stream.write(
                "\t".join(
                    " ".join(map(str, record.get(m, record["any"]))) for m in METHODS
                )
                + "\n"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    with read(OUT / "forms") as mask:
        write(Index(SOURCE / "index"), memoryview(mask), args.split, args.limit)
