"""Use equality of counts within aligned intervals, then re-open smaller intervals."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.replay import (
    ordered,
    project,
    request,
    step,
    transpose,
)
from ai.training.revisions.locations.write import SCOPE, base

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.replay import Matches
    from ai.training.revisions.locations.write import Numbers, Task

METHODS = tuple(
    name + suffix
    for name in (
        "ordinal",
        "firsts",
        "one",
        "two",
        "interval",
        "mutual",
        "count_first",
        "position_first",
        "reverse",
    )
    for suffix in ("", "_agree")
)


def assign(
    x: Numbers, y: Numbers, *, reverse: bool = False, equal: bool = True
) -> Matches:
    """Assign by occurrence number inside a fixed interval."""
    left: dict[int, list[int]] = defaultdict(list)
    right: dict[int, list[int]] = defaultdict(list)
    for i, w in enumerate(x):
        if w:
            left[w].append(i)
    for i, w in enumerate(y):
        if w:
            right[w].append(i)
    extra = {}
    for w in left.keys() & right.keys():
        if equal and len(left[w]) != len(right[w]):
            continue
        js = right[w][::-1] if reverse else right[w]
        extra.update(zip(left[w], js, strict=equal))
    return extra


def within(item: Task, state: Matches, *, reverse: bool = False) -> Matches:
    """Both axes must have an empty interval between the same two known pairs."""
    x, y = item.x, item.y
    bounds = [(-1, -1), *sorted(state.items()), (len(x), len(y))]
    following = dict(pairwise([-1, *sorted(state.values()), len(y)]))
    additions = {}
    for (a, b), (c, d) in pairwise(bounds):
        if c <= a + 1 or d <= b + 1 or following[b] != d:
            continue
        matches = assign(x[a + 1 : c], y[b + 1 : d], reverse=reverse)
        for i, j in matches.items():
            additions[a + 1 + i] = b + 1 + j
    return additions


class History(NamedTuple):
    """Only the first two and the final states are needed for the observations."""

    first: Matches
    second: Matches
    last: Matches
    rounds: int


def grow(item: Task, initial: Matches, rule: str) -> History:
    """Give priority to the specified evidence and require productive rounds."""
    state = initial
    n = 0
    first = second = initial
    while True:
        if rule in {"interval", "reverse", "count_first"}:
            added = within(item, state, reverse=rule == "reverse")
            if not added and rule == "count_first":
                added = step(item.x, item.y, state, "last")
        elif rule in {"mutual", "position_first"}:
            added = step(item.x, item.y, state, "last")
            if not added and rule == "position_first":
                added = within(item, state)
        else:
            raise ValueError("Unknown priority")
        if not added:
            return History(first, second, state, n)
        if state.keys() & added.keys():
            raise ValueError("Attempted to move an existing pair")
        # Keep earlier rounds intact for the paired comparisons.
        state = {**state, **added}
        transpose(state)
        n += 1
        if n == 1:
            first = state
        if n <= 2:
            second = state


class Decision(NamedTuple):
    """Explicitly preserve paragraph and query IDs across the two studies."""

    old: int
    at: int
    new: int
    rounds: int
    initial: int
    added: int
    later: int
    positions: Numbers


def decisions(item: Task) -> Iterator[Decision]:
    """Project all recorded hidden positions without knowing their identities."""
    initial = ordered(item.x, item.y)
    local = grow(item, initial, "interval")
    sets = [
        initial,
        assign(item.x, item.y, equal=False),
        local.first,
        local.second,
        local.last,
        *(
            grow(item, initial, key).last
            for key in ("mutual", "count_first", "position_first", "reverse")
        ),
    ]
    for p in item.queries:
        answers = tuple(
            q if 0 <= q < len(item.y) else -1
            for state in sets
            for q in project(state, p)
        )
        yield Decision(
            item.old,
            p,
            item.new,
            local.rounds,
            len(initial),
            len(local.first) - len(initial),
            len(local.last) - len(local.first),
            answers,
        )


def write(work: Path) -> None:
    """Keep raw observations separate from the assessment of their locations."""
    with TemporaryDirectory(dir=work) as folder:
        file = Path(folder) / "projected"
        with (
            (work / "requests").open(encoding="ascii") as source,
            file.open("w", encoding="ascii") as output,
        ):
            for line in source:
                for item in decisions(request(line)):
                    print(*item[:-1], *item.positions, file=output, sep="\t")
        file.replace(work / "intervals")


def read(work: Path) -> Iterator[Decision]:
    """Verify the number of columns in each forecast."""
    with (work / "intervals").open(encoding="ascii") as source:
        for line in source:
            old, p, new, rounds, n, one, later, *options = map(int, line.split())
            if len(options) != len(METHODS) or min(options) < -1:
                raise ValueError("Invalid interval forecast")
            yield Decision(old, p, new, rounds, n, one, later, tuple(options))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    write(base(args.split, args.scope))
