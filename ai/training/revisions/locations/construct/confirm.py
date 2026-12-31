"""Test whether newly inserted words return to the earlier positions they used."""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.revisions.locations import interval, replay
from ai.training.revisions.locations.construct import paths, write
from ai.training.revisions.locations.write import Task

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.write import Action, Forecast

METHODS = (
    "one_check",
    "stable",
    "edges",
    "order",
    "local",
    "unanimous",
    "count",
    "agree",
    "count_copy",
    "agree_copy",
    "unanimous_copy",
    "both_copy",
)


class Origins:
    """Use the primary path to identify the donor of each whole interval."""

    def __init__(self, x: Text, y: Text, primary: Action) -> None:
        """Derive donor coordinates without the hidden reference."""
        self.x = x
        self.y = y
        self.cached: dict[tuple[Action, str], replay.Matches] = {}
        if not primary:
            self.donors: dict[int, int] = {}
            return
        m, n = len(x), len(y)
        path = paths.extremes(paths.levels(x, y), m, n)[0]
        origins = ((-1, -1), *path, (m, n))
        self.donors = {
            j: a + 1 for (a, b), (i, j) in pairwise(origins) if j == b + 1 and i > a + 1
        }
        if write.transfer(x, y, path) != primary:
            raise ValueError("Different starting path")

    def match(self, action: Action, rule: str) -> replay.Matches:
        """Rebuild the proposed paragraph and obtain an independent pairing."""
        key = (action, rule)
        if key not in self.cached:
            z = write.construct(self.y, action)
            if z == self.x:
                self.cached[key] = {k: k for k in range(len(z))}
            else:
                initial = replay.ordered(self.x, z)
                task = Task(0, 0, 0, self.x, z, (), (), ())
                self.cached[key] = (
                    initial
                    if rule == "order"
                    else interval.grow(task, initial, rule).last
                )
        return self.cached[key]

    def keep(self, action: Action, rule: str, *, edges: bool) -> Action:
        """Test a whole span at once, including both delimiting positions if requested."""
        if not action:
            return ()
        alignment = self.match(action, rule)
        if edges:
            alignment = {
                **alignment,
                -1: -1,
                len(self.x): len(self.y) + sum(len(words) for _, words in action),
            }
        prior = 0
        retained = []
        for gap, words in action:
            a, b = self.donors[gap], gap + prior
            if self.x[a : a + len(words)] != words:
                raise ValueError("The donor supplied a different word")
            left, right = (-1, len(words) + 1) if edges else (0, len(words))
            if all(alignment.get(a + k) == b + k for k in range(left, right)):
                retained.append((gap, words))
            prior += len(words)
        return tuple(retained)

    def steps(
        self, action: Action, rule: str = "count_first", *, edges: bool = False
    ) -> tuple[Action, ...]:
        """Record each productive withdrawal and terminate when every span returns."""
        states = [action]
        while action:
            updated = self.keep(action, rule, edges=edges)
            if updated == action:
                break
            if len(updated) >= len(action):
                raise ValueError("No progress")
            states.append(updated)
            action = updated
        return tuple(states)


def by_count(x: Text, y: Text, primary: Action) -> Action:
    """Use only the two total multiplicities of each donated spelling."""
    if not primary:
        return ()
    before, after = Counter(x), Counter(write.construct(y, primary))
    return tuple(
        (gap, words)
        for gap, words in primary
        if all(after[w] <= before[w] for w in words)
    )


def additions(x: Text, y: Text, data: Forecast) -> Iterator[Action]:
    """Apply each confirmation to the same recorded choices."""
    actions = data.choices()
    first = actions["primary"]
    trial = Origins(x, y, first)
    states = trial.steps(first)
    yield states[min(1, len(states) - 1)]
    yield states[-1]
    yield trial.steps(first, edges=True)[-1]
    yield trial.steps(first, "order")[-1]
    yield trial.steps(first, "interval")[-1]
    yield trial.steps(actions["all_agree"])[-1]
    count = by_count(x, y, first)
    agreement = tuple(sorted(set(first) & set(actions["both"])))
    yield count
    yield agreement
    for check in (count, agreement, actions["all_agree"], actions["both"]):
        yield first if data.length == len(y) else check


def compact(
    x: Text, y: Text, data: Forecast
) -> tuple[tuple[Action, ...], tuple[int, ...]]:
    """Store an action only once even if methods make the same choice."""
    index: dict[Action, int] = {}
    refs = tuple(index.setdefault(a, len(index)) for a in additions(x, y, data))
    if len(refs) != len(METHODS):
        raise ValueError("Missing supplement")
    return tuple(index), refs


def read(line: str) -> dict[str, Action]:
    """Restore named decisions for the scorer."""
    rows, refs = json.loads(line)
    table = tuple(tuple((j, tuple(span)) for j, span in action) for action in rows)
    return {name: table[i] for name, i in zip(METHODS, refs, strict=True)}


if __name__ == "__main__":
    for line in sys.stdin:
        question, output = line.split("\t")
        reply = compact(*write.inputs(question), write.read(output))
        print(json.dumps(reply, separators=(",", ":")))
