"""Independently assign each occurrence in Python and test individual removals."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.locations.score import Reply, read
from ai.training.revisions.locations.write import METHODS, SCOPE, Task, base

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.corpus.revisions.controls import Location
    from ai.training.revisions.locations.write import Numbers

type Matches = dict[int, int]


def request(line: str) -> Task:
    """Interpret an independent writer input with all local IDs."""
    old, new, strict, m, n, k, s, t, *values = map(int, line.split())
    stream = iter(values)
    x = tuple(next(stream) for _ in range(m))
    y = tuple(next(stream) for _ in range(n))
    queries = tuple(next(stream) for _ in range(k))
    seeds = tuple((next(stream), next(stream)) for _ in range(s))
    triples = tuple((next(stream), next(stream)) for _ in range(t))
    if next(stream, None) is not None:
        raise ValueError("Trailing fields")
    return Task(old, new, strict, x, y, queries, seeds, triples)


def transpose(state: Matches) -> Matches:
    """Disallow any second claim on a destination."""
    back = {v: k for k, v in state.items()}
    if len(back) != len(state):
        raise ValueError("Double assignment")
    return back


def ordered(x: Numbers, y: Numbers) -> Matches:
    """Pair equal counts by scanning from the left, with a separate tally per word."""
    a, b = Counter(x), Counter(y)
    waiting: dict[int, list[int]] = defaultdict(list)
    for q in reversed(range(len(y))):
        w = y[q]
        if w and b[w] == a[w]:
            waiting[w].append(q)
    return {p: waiting[w].pop() for p, w in enumerate(x) if w in waiting}


def nearest(positions: list[int], p: int, *, late: bool = False) -> list[int]:
    """List neighboring origins ordered by distance, deciding ties explicitly."""
    i = bisect_left(positions, p)
    options = positions[max(0, i - 1) : i + 1]
    if late:
        options.reverse()
    return sorted(options, key=lambda a: abs(a - p))


def claims(x: Numbers, y: Numbers, state: Matches, rule: str) -> dict[Location, int]:
    """Record possible new edges with the distance to their proposing origin."""
    if not state:
        return {}
    anchors = sorted(state)
    taken = set(state.values())
    out: dict[Location, int] = {}
    for p, word in enumerate(x):
        if not word or p in state:
            continue
        options = nearest(anchors, p, late=rule == "late")
        for a in options if rule == "sides" else options[:1]:
            q = p + state[a] - a
            if not 0 <= q < len(y) or not y[q] or q in taken:
                continue
            if rule == "blind" or word == y[q]:
                out.setdefault((p, q), abs(p - a))
    return out


def step(x: Numbers, y: Numbers, state: Matches, rule: str) -> Matches:
    """Count competing offers before resolving any conflict."""
    old = claims(x, y, state, rule)
    if rule == "forward":
        pairs: Matches = {}
        for p, q in sorted(old, key=lambda item: (old[item], item[0])):
            pairs.setdefault(q, p)
        return transpose(pairs)
    newer = claims(y, x, transpose(state), rule)
    good = [(p, q) for p, q in old if (q, p) in newer]
    a, b = Counter(p for p, _ in good), Counter(q for _, q in good)
    return {p: q for p, q in good if a[p] == b[q] == 1}


def twisted(y: Numbers, state: Matches) -> Numbers:
    """Keep the seed positions and actual hidden cells untouched."""
    values = list(y)
    reserved = set(state.values())
    sites = [j for j, w in enumerate(y) if w and j not in reserved]
    for k, j in enumerate(sites):
        values[j] = y[sites[k - 1]]
    return tuple(values)


def stages(item: Task, rule: str, forbidden: Location | None = None) -> list[Matches]:
    """Apply all additions at once. A forbidden pair can never be admitted."""
    initial = dict(item.seeds)
    if rule == "backward":
        history = [transpose(initial)]
        x, y, mode = item.y, item.x, "forward"
    else:
        history = [initial]
        x = item.x
        y = twisted(item.y, initial) if rule == "rotated" else item.y
        mode = rule
    while True:
        current = history[-1]
        added = step(x, y, current, mode)
        if forbidden:
            p, q = forbidden
            if added.get(p) == q:
                del added[p]
        if not added:
            return [transpose(s) for s in history] if rule == "backward" else history
        if current.keys() & added.keys():
            raise ValueError("Reassignment")
        combined = current | added
        transpose(combined)
        history.append(combined)


def project(state: Matches, p: int, *, late: bool = False) -> tuple[int, int]:
    """Read the proposed displacement and the two-sided agreement."""
    shifts = [state[a] - a for a in nearest(sorted(state), p, late=late)]
    if not shifts:
        return -1, -1
    offset = p + shifts[0]
    return offset, offset if len(shifts) == 2 and len(set(shifts)) == 1 else -1


def answer(item: Task) -> Iterator[Reply]:
    """Recover each independent writer column from local visible positions."""
    history = stages(item, "last")
    versions = {
        "triple": dict(item.triples),
        "ordinal": ordered(item.x, item.y),
        "seed": history[0],
        "one": history[min(1, len(history) - 1)],
        "two": history[min(2, len(history) - 1)],
        "last": history[-1],
        "late_seed": history[0],
    }
    for k in ("forward", "backward", "blind", "rotated", "sides", "late"):
        versions[k] = stages(item, k)[-1]
    first, second = len(versions["one"]), len(versions["two"])
    for p in item.queries:
        answers = {"start": p, "end": p + len(item.y) - len(item.x)}
        for key, state in versions.items():
            a, b = project(state, p, late=key.startswith("late"))
            answers[key], answers[key + "_agree"] = a, b
        options = tuple(
            answers[key] if 0 <= answers[key] < len(item.y) else -1 for key in METHODS
        )
        yield Reply(
            item.old,
            p,
            item.new,
            item.strict,
            len(item.seeds),
            len(history) - 1,
            first - len(item.seeds),
            second - first,
            len(history[-1]) - second,
            options,
        )


def checked(work: Path) -> Iterator[tuple[Task, list[Reply]]]:
    """Use the two recorded files only. The source words are not needed."""
    with (
        (work / "requests").open(encoding="ascii") as inp,
        (work / "positions").open(encoding="ascii") as out,
    ):
        for row in inp:
            task = request(row)
            yield task, [read(next(out)) for _ in task.queries]
        if next(out, None):
            raise ValueError("Extra output")


def compare(tasks: Iterable[tuple[Task, list[Reply]]], *, every: int) -> None:
    """Check every request or all multi-round questions and one in every N others."""
    records = questions = 0
    for i, (item, seen) in enumerate(tasks):
        if i % every and seen[0].steps < 2:
            continue
        records += 1
        for expected, actual in zip(answer(item), seen, strict=True):
            questions += 1
            if expected != actual:
                raise ValueError((item, expected, actual))
    print(records, "paragraphs,", questions, "questions,", len(METHODS), "columns")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    parser.add_argument("--every", type=int, default=1)
    args = parser.parse_args()
    compare(checked(base(args.split, args.scope)), every=args.every)
