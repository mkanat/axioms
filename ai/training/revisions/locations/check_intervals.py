"""Independently replay all interval methods from the recorded masked integers."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.locations import interval
from ai.training.revisions.locations.replay import request
from ai.training.revisions.locations.write import SCOPE, base

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.write import Numbers, Task

type Pairs = dict[int, int]
type Uses = dict[tuple[int, int, int], list[int]]


def adjacent(x: Numbers, labels: Pairs) -> Uses:
    """Group each unclaimed word by the identities of its neighbors on both sides."""
    result: Uses = defaultdict(list)
    left = -1
    origins = iter(sorted(labels))
    next_position = next(origins, -1)
    right = labels.get(next_position, -2)
    for p, value in enumerate(x):
        if p == next_position:
            left = right
            next_position = next(origins, -1)
            right = labels.get(next_position, -2)
        elif value:
            result[(left, right, value)].append(p)
    return result


def local(
    job: Task, state: Pairs, *, backwards: bool = False, unequal: bool = False
) -> Pairs:
    """Match repeated uses only when they lie between the same two known pairs."""
    x = adjacent(job.x, {p: p for p in state})
    y = adjacent(job.y, {q: p for p, q in state.items()})
    result: Pairs = {}
    for key, left in x.items():
        right = y.get(key)
        if right and (unequal or len(left) == len(right)):
            if backwards:
                right.reverse()
            result.update(zip(left, right, strict=not unequal))
    return result


def from_nearest(p: int, state: Pairs) -> int:
    """Scan every existing origin and apply the original tie rule."""
    a = min(state, key=lambda i: (abs(i - p), i))
    return state[a] + p - a


def mutual(job: Task, state: Pairs) -> Pairs:
    """Check equality in the forward direction before attempting the return."""
    new: Pairs = {}
    reverse = {q: p for p, q in state.items()}
    if state:
        for p, word in enumerate(job.x):
            if word and p not in state:
                q = from_nearest(p, state)
                if (
                    0 <= q < len(job.y)
                    and job.y[q] == word
                    and q not in reverse
                    and from_nearest(q, reverse) == p
                ):
                    new[p] = q
    return new


def histories(job: Task, first: Pairs, schedule: str) -> list[Pairs]:
    """Test both priorities directly by successive application of allowed steps."""
    versions = [first]
    while True:
        state = versions[-1]
        for rule in schedule:
            added = (
                mutual(job, state)
                if rule == "p"
                else local(job, state, backwards=rule == "r")
            )
            if added:
                versions.append(state | added)
                break
        else:
            return versions


def proposals(state: Pairs, at: int, n: int) -> tuple[int, int]:
    """Keep the two sides distinct until exact agreement is known."""
    if not state:
        return -1, -1
    choice = from_nearest(at, state)
    if choice < 0 or choice >= n:
        return -1, -1
    a = max((k for k in state if k < at), default=-1)
    b = min((k for k in state if k > at), default=-1)
    same = min(a, b) >= 0 and state[a] - a == state[b] - b
    return choice, choice if same else -1


def expected(job: Task) -> Iterator[interval.Decision]:
    """Derive all eighteen integer offers for each question in a paragraph."""
    initial = local(job, {})
    states = histories(job, initial, "c")
    first = states[min(1, len(states) - 1)]
    paths = (
        initial,
        local(job, {}, unequal=True),
        first,
        states[min(2, len(states) - 1)],
        states[-1],
        *(histories(job, initial, schedule)[-1] for schedule in ("p", "cp", "pc", "r")),
    )
    for p in job.queries:
        yield interval.Decision(
            job.old,
            p,
            job.new,
            len(states) - 1,
            len(initial),
            len(first) - len(initial),
            len(states[-1]) - len(first),
            tuple(q for state in paths for q in proposals(state, p, len(job.y))),
        )


def run(split: str, scope: str) -> None:
    """Require equality at every stage on every forecast, including abstentions."""
    work = base(split, scope)
    actual = interval.read(work)
    questions = paragraphs = 0
    with (work / "requests").open(encoding="ascii") as source:
        for line in source:
            paragraphs += 1
            for decision in expected(request(line)):
                questions += 1
                other = next(actual)
                if other != decision:
                    raise ValueError((other, decision))
    if next(actual, None):
        raise ValueError("Surplus interval decision")
    print(
        paragraphs,
        "paragraphs,",
        questions,
        "questions,",
        len(interval.METHODS),
        "columns",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope)
