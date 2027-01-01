"""External checks on frozen alignment decisions."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations, pairwise, product
from typing import TYPE_CHECKING

from ai.training.voynich.construct.columns import part

from .align import counts

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterator

    from ai.training.voynich.construct.data import Edge, Rows

    from .align import Frames, Scores, Stage

type Labels = dict[str, set[str]]
type Choice = tuple[Edge, Edge]
type Bucket = tuple[int, int, int]


def positions(rows: Rows, words: set[str]) -> Labels:
    """Every observed immediate signed neighbor, including at row boundaries."""
    seen: Labels = {w: set() for w in words}
    for row in rows:
        for x, y in pairwise(row):
            if x in words:
                seen[x].add("+" + y)
            if y in words:
                seen[y].add("-" + x)
    return seen


def novel(train: Rows, held: Rows, words: set[str]) -> Labels:
    """Only fresh contacts in unseen documents can confirm a prediction."""
    frequency = counts(held)
    before = positions(train, words)
    after = positions(held, words)
    return {w: after[w] - before[w] for w in words if frequency[w]}


def separate(groups: Frames) -> Scores:
    """Project the same joint observations onto their two sides independently."""
    signed = {
        x: {"-" + lft for lft, _ in row} | {"+" + rgt for _, rgt in row}
        for x, row in groups.items()
    }
    result: Scores = {}
    for x, y in combinations(sorted(groups), 2):
        n = len(signed[x] & signed[y])
        result[(x, y)] = n / (len(signed[x]) + len(signed[y]) - n)
    return result


def choices(stage: Stage, labels: Labels, held: Counter[str]) -> Iterator[Choice]:
    """Match two alternatives, one sharing the examined property and one lacking it."""
    pool = sorted(set(stage.groups) & labels.keys())
    ends = {w: (part(w, 1), part(w, -1)) for w in pool}
    sizes = {w: (stage.frequency[w].bit_length(), held[w].bit_length()) for w in pool}
    for x in pool:
        start, end = ends[x]
        groups: dict[Bucket, tuple[list[Edge], list[Edge]]] = defaultdict(
            lambda: ([], [])
        )
        for y in pool:
            if x == y:
                continue
            f, h = sizes[y]
            key = (f, h, int(start == ends[y][0]) + int(end == ends[y][1]))
            hit = not labels[x].isdisjoint(labels[y])
            groups[key][int(hit)].append((x, y) if x < y else (y, x))
        for no, yes in groups.values():
            yield from product(yes, no)


type Transitions = tuple[int, ...]
TRANSITIONS = "wrong_wrong wrong_tie wrong_right tie_wrong tie_tie tie_right right_wrong right_tie right_right"


def evaluate(
    questions: Iterator[Choice],
    methods: dict[str, Scores],
    contrasts: list[tuple[str, str]],
) -> Iterator[tuple[str, str, Transitions]]:
    """Tabulate paired outcomes for each contrast on exactly the same choices."""
    unique = {id(scores): scores for scores in methods.values()}
    order = list(unique)
    indices = {k: order.index(id(v)) for k, v in methods.items()}
    totals: dict[tuple[int, int], list[int]] = {
        (indices[x], indices[y]): [0] * 9 for x, y in contrasts
    }
    tied = [0] * 9
    rows = list(unique.values())
    for yes, no in questions:
        results = []
        for scores in rows:
            pos, neg = scores[yes], scores[no]
            results.append(2 if pos > neg else int(pos == neg))
        for (a, b), table in totals.items():
            table[3 * results[a] + results[b]] += 1
        if results[indices["separate"]] == 1:
            tied[3 * results[indices["literal"]] + results[indices["A"]]] += 1
    yield "literal_ties", "A", tuple(tied)
    for x, y in contrasts:
        yield x, y, tuple(totals[(indices[x], indices[y])])
