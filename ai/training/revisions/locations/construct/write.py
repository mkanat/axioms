"""Construct from two unlabeled rows, retaining possible counts and gap spellings."""

from __future__ import annotations

import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations import interval, replay
from ai.training.revisions.locations.construct.paths import analyze
from ai.training.revisions.locations.write import Task

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Chain, Support, Text

type Action = tuple[tuple[int, tuple[int, ...]], ...]
METHODS = (
    "primary",
    "latest",
    "all_agree",
    "extreme_agree",
    "one_token",
    "greedy",
    "backward",
    "unique",
    "one",
    "last",
    "ordinal",
    "local",
    "both",
)


def inputs(line: str) -> tuple[Text, Text]:
    """Read exactly the supplied arrays with no origin or omitted-position flags."""
    m, n, *body = map(int, line.split())
    if min(m, n) < 0 or len(body) != m + n or any(k <= 0 for k in body):
        raise ValueError("Malformed writer input")
    return tuple(body[:m]), tuple(body[m:])


def greedy(x: Text, y: Text) -> Chain:
    """Take the next occurrence of a visible Mass whenever one is available."""
    positions: dict[int, list[int]] = defaultdict(list)
    for i, word in enumerate(x):
        positions[word].append(i)
    after = -1
    result = []
    for j, word in enumerate(y):
        places = positions.get(word, [])
        k = bisect_right(places, after)
        if k < len(places):
            after = places[k]
            result.append((after, j))
    return tuple(result)


def backwards(x: Text, y: Text) -> Chain:
    """Read the same ordered operation from the other boundary."""
    return tuple(
        (len(x) - i - 1, len(y) - j - 1) for i, j in reversed(greedy(x[::-1], y[::-1]))
    )


def transfer(x: Text, y: Text, order: Chain) -> Action:
    """Use intervals bracketed by consecutive origins on both sides in order."""
    bounds = ((-1, -1), *order, (len(x), len(y)))
    return tuple(
        sorted(
            (j, x[a + 1 : i])
            for (a, b), (i, j) in pairwise(bounds)
            if i > a + 1 and j == b + 1
        )
    )


def from_chains(x: Text, y: Text, support: Support) -> Iterator[Action]:
    """Keep a projection on one path or demand independent agreements."""
    first = transfer(x, y, support.first)
    last = transfer(x, y, support.last)
    yield first
    yield last
    yield tuple((j, span) for j, span in first if len(support.options[j]) == 1)
    yield tuple(sorted(set(first) & set(last)))
    yield tuple((j, span) for j, span in first if len(span) == 1)
    yield transfer(x, y, greedy(x, y))
    yield transfer(x, y, backwards(x, y))


def from_origins(x: Text, y: Text) -> Iterator[Action]:
    """Reuse the position operations without observing any contracted coordinates."""
    equal = replay.ordered(x, y)
    counts = Counter(x)
    initial = tuple((i, j) for i, j in equal.items() if counts[x[i]] == 1)
    task = Task(0, 0, 0, x, y, (), initial, ())
    positions = replay.stages(task, "last")
    for state in (
        positions[0],
        positions[min(len(positions) - 1, 1)],
        positions[-1],
        equal,
        interval.grow(task, equal, "interval").last,
        interval.grow(task, equal, "count_first").last,
    ):
        yield transfer(x, y, tuple(sorted(state.items())))


def construct(y: Text, action: Action) -> Text:
    """Expand the paragraph by the selected words at all proposed gaps."""
    result: list[int] = []
    start = 0
    for gap, words in action:
        if gap < start or gap > len(y) or not words:
            raise ValueError("Bad proposed interval")
        result.extend(y[start:gap])
        result.extend(words)
        start = gap
    result.extend(y[start:])
    return tuple(result)


class Forecast(NamedTuple):
    """Preserve the complete procedure outputs with one copy of each action."""

    length: int
    required: tuple[int, ...]
    optional: tuple[int, ...]
    ambiguous: tuple[tuple[int, tuple[tuple[int, ...], ...]], ...]
    actions: tuple[Action, ...]
    indexes: tuple[int, ...]

    def choices(self) -> dict[str, Action]:
        """Recover all named actions, keeping methods with identical results."""
        return {k: self.actions[i] for k, i in zip(METHODS, self.indexes, strict=True)}


def predict(x: Text, y: Text) -> Forecast:
    """Keep each jointly proposed sequence separate from interval uncertainty."""
    support = analyze(x, y)
    actions: dict[Action, int] = {}
    all_methods = (*from_chains(x, y, support), *from_origins(x, y))
    indexes = tuple(actions.setdefault(item, len(actions)) for item in all_methods)
    variants = tuple(
        (j, tuple(sorted(words)))
        for j, words in enumerate(support.options)
        if len(words) > 1
    )
    if len(indexes) != len(METHODS):
        raise ValueError("Unlisted writer")
    return Forecast(
        len(support.first),
        tuple(sorted(support.mandatory)),
        tuple(sorted(support.optional)),
        variants,
        tuple(actions),
        indexes,
    )


def read(line: str) -> Forecast:
    """Restore immutable local IDs for inspection and scoring."""
    length, required, optional, ambiguous, actions, indexes = json.loads(line)
    return Forecast(
        length,
        tuple(required),
        tuple(optional),
        tuple((j, tuple(tuple(w) for w in ws)) for j, ws in ambiguous),
        tuple(tuple((j, tuple(words)) for j, words in edits) for edits in actions),
        tuple(indexes),
    )


if __name__ == "__main__":
    for row in sys.stdin:
        print(json.dumps(predict(*inputs(row)), separators=(",", ":")))
