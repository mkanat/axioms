"""Separate recognizing a return from placing it at the right position."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import load, trials
from ai.training.recurrence.policy import use

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.recurrence.ledger import Trial


class Return(NamedTuple):
    """A visible Collection and its proposed and actual placement(s)."""

    row: int
    width: int
    step: int
    actual: tuple[int, ...]

    @classmethod
    def observe(cls, t: Trial) -> Return:
        """Report only whole Xs within the next six actual positions."""
        w = int(t.data["w"])
        v = t.vote("move")
        x = t.visible[:w]
        actual = tuple(i for i in range(7 - w) if t.answer[i : i + w] == x)
        return cls(t.row, w, v.step if use(v) and v.step + w <= 6 else 6, actual)


def exchanged(chosen: Sequence[Return]) -> float:
    """Choose an offset from another page at the same width, preserving its prevalence."""
    totals: dict[int, Counter[int]] = defaultdict(Counter)
    pages: dict[tuple[int, int], Counter[int]] = defaultdict(Counter)
    for r in chosen:
        if r.step + r.width > 6:
            raise ValueError("Only whole proposed returns can be exchanged")
        totals[r.width][r.step] += 1
        pages[(r.width, r.row)][r.step] += 1
    result = 0.0
    for r in chosen:
        all_at_width = totals[r.width]
        local = pages[(r.width, r.row)]
        n = all_at_width.total() - local.total()
        if not n:
            raise ValueError("No independent page at this width")
        result += sum(all_at_width[h] - local[h] for h in r.actual) / n
    return result


def show(items: Iterable[Return]) -> None:
    """Include all uncovered positions in the confusion table."""
    table: Counter[tuple[int, int]] = Counter()
    chosen = []
    for r in items:
        table[(r.step, r.actual[0] if r.actual else 6)] += 1
        if r.step < 6:
            chosen.append(r)
    print("proposed/first", *range(6), "none")
    for i in range(7):
        print(i if i < 6 else "none", *(table[(i, j)] for j in range(7)))
    print("all, any actual, chosen, any among chosen, placed, exchanged")
    print(
        table.total(),
        sum(v for (_, a), v in table.items() if a < 6),
        len(chosen),
        sum(bool(r.actual) for r in chosen),
        sum(r.step in r.actual for r in chosen),
        f"{exchanged(chosen):.2f}",
    )


def run(split: str) -> None:
    """Use only signed positions in the observed text when checking the proposal."""
    v = load(split)
    rows = [Return.observe(t) for t in trials(split, v)]
    print("all eligible")
    show(rows)
    print("multiword only")
    show(r for r in rows if r.width > 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
