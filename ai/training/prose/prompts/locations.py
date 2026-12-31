"""Reveal three earlier name locations in a separate conditional test."""

from __future__ import annotations

import re
from collections import Counter
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.masked import TASKS
from ai.training.prose.prompts.source import SLOTS, fold, key, rows
from ai.training.prose.prompts.stream import digest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.live.engine import Reader
    from ai.training.prose.prompts.stream import Strings

UNNAMED = TASKS / "locations.tsv"
PREFERENCES = TASKS / "locations.digest"
LEXICAL_IDS = TASKS / "links.tsv"
LEXICAL = TASKS / "links.counts"
type Triple = tuple[int, int, int]


class Locations(NamedTuple):
    """The candidate is the slot immediately following an offered phrase."""

    statements: tuple[Strings, ...]
    requests: tuple[Strings, ...]

    def fields(self) -> Strings:
        """Print just the text before each possible origin and the three questions."""
        return tuple(" ".join(row) for row in (*self.statements, *self.requests))

    def code(self) -> str:
        """Bind the masked order of all six fields."""
        return key(*self.fields())[:24]

    def unique(self) -> tuple[frozenset[str], ...]:
        """Filter to terms that discriminate at least one of the three locations."""
        use = Counter(w for s in self.statements for w in set(s))
        return tuple(frozenset(w for w in s if use[w] == 1) for s in self.statements)

    def unseen(self, text: Strings) -> frozenset[str]:
        """Read only query terms absent from all three statements."""
        return frozenset(text).difference(*self.statements)


class PositionKey(NamedTuple):
    """Hold the assignment back until predictions are sealed."""

    family: str
    style: str
    problem: Locations
    assignment: Triple


def keys() -> Iterator[PositionKey]:
    """Shuffle the original slots and the requested roles independently."""
    for q in rows("roster"):
        a, b, c, end = re.split(r"\{[ABC]\}\.", q.fields[0])
        if end.strip():
            raise ValueError("Unexpected text after last location")
        prior = tuple(map(fold, (a, b, c)))
        order = sorted(SLOTS, key=lambda j, p=prior: key("record", p[j]))
        for style, first in (("echo", 1), ("reword", 4)):
            lead = "according to the record , " if first == 1 else ""
            requests = tuple(fold(lead + s) for s in q.fields[first : first + 3])
            indexed = sorted(SLOTS, key=lambda j, r=requests: key("request", r[j]))
            task = Locations(
                tuple(prior[i] for i in order), tuple(requests[j] for j in indexed)
            )
            x, y, z = (order.index(j) for j in indexed)
            yield PositionKey(q.key, style, task, (x, y, z))


def sheets() -> str:
    """Register the locations without giving away their assignment."""
    return "".join(
        sorted(
            "\t".join((r.problem.code(), *r.problem.fields())) + "\n" for r in keys()
        )
    )


def label_hash() -> str:
    """Freeze the full set of correct links."""
    return (
        key(
            *sorted((r.family, r.style, r.problem.code(), r.assignment) for r in keys())
        )
        + "\n"
    )


def tasks(path: Path = UNNAMED) -> Iterator[Locations]:
    """Only anonymous positions and text cross the observation boundary."""
    seen = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            code, *words = line.rstrip("\n").split("\t")
            arms = tuple(tuple(s.split()) for s in words)
            task = Locations(arms[:3], arms[3:])
            if (
                len(arms) != 6
                or code != task.code()
                or code in seen
                or len(set(arms[3:])) != 3
            ):
                raise ValueError("Invalid side information")
            seen.add(code)
            yield task


def pairs(items: Iterator[Locations]) -> list[tuple[str, str]]:
    """Observe the union of all required unordered word pairs just once."""
    required = set()
    for task in items:
        anchors = frozenset().union(*task.unique())
        extras = frozenset().union(*(task.unseen(t) for t in task.requests))
        required.update(
            (x, y) if x < y else (y, x) for x, y in product(anchors, extras)
        )
    return sorted(required)


def release() -> None:
    """Wait for the full open roster ledger, then provide the three positions."""
    if len(bundle().book("roles")) != 20736:
        raise ValueError("Incomplete open trial")
    TASKS.mkdir(exist_ok=True, parents=True)
    UNNAMED.write_text(sheets(), encoding="utf-8")
    PREFERENCES.write_text(label_hash(), encoding="utf-8")
    print(digest(UNNAMED), "masked locations")


def counts(reader: Reader, path: Path) -> None:
    """Preserve both spellings and minimize work with the rarer traversal trigger."""

    def cost(w: int) -> int:
        return reader.counts[w + 1] - reader.counts[w] if w < reader.names.known else 0

    with path.open("w", encoding="utf-8") as f:
        for index, (x, y) in enumerate(pairs(tasks())):
            a, b = reader.names.number(x), reader.names.number(y)
            print(index, a, b, int(cost(b) < cost(a)), sep="\t", file=f)


if __name__ == "__main__":
    release()
