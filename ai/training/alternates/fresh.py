"""Distinguish new corroborating evidence from rechecking an old spelling pair."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.alternates.common import DATA
from ai.training.alternates.discovery import Count
from ai.training.alternates.layout.orders import proposals
from ai.training.alternates.nominate import Winner
from ai.training.alternates.references import confirmed, mentions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.references import Identity


def checked(split: str) -> Iterator[tuple[str, int, int]]:
    """Read the complete pairs checked on this partition in each main comparison."""
    with (DATA / f"{split}.verified").open(encoding="utf-8") as f:
        for line in f:
            level, method, _, x, y, *_ = line.split("\t")
            yield f"{method}_{level}", int(x), int(y)
    forward, _ = proposals()
    with (DATA / f"{split}.direct").open(encoding="utf-8") as f:
        for line in f:
            level, method, role, support, a, b, *_ = line.split("\t")
            if role != "0" or method in {"opening", "reverse"}:
                continue
            x, y = int(a), int(b)
            yield f"{method}_{level}", x, y
            if level != "1" or method != "transfer":
                continue
            p = forward[x]
            if p.partner != y or p.score != int(support):
                raise ValueError("Inconsistent direct proposal")
            if x < y and p.separate() and y in forward and forward[y].partner == x:
                yield "distinct", x, y
                if min(p.score, p.other) >= 2:
                    yield "distinct_twice", x, y
                if min(p.score, p.other) >= 5:
                    yield "distinct_five", x, y


def groups(
    x: int,
    y: int,
    labels: dict[int, Identity],
    prior: dict[int, Identity],
    seen: set[int],
) -> Iterator[str]:
    """Group current pairs by evidence available in development."""
    a, b = labels[x], labels[y]
    if not a.separate(b):
        raise ValueError("Inseparable witnesses")
    if x in prior and y in prior and prior[x].separate(prior[y]):
        yield "rechecked"
        if a.target != prior[x].target or b.target != prior[y].target:
            yield "changed"
    else:
        yield "first_check"
    if a.target not in seen and b.target not in seen:
        yield "new_targets"


def run(split: str) -> None:
    """Check unchanged training proposals against two sets of held-out pages."""
    labels = confirmed(split)
    prior = confirmed("dev")
    seen = {m.target for m in mentions("dev") if m.target > 0}
    counts: dict[str, dict[str, Count]] = {}
    for name, x, y in checked(split):
        if name not in counts:
            counts[name] = {
                k: Count()
                for k in ("first_check", "rechecked", "changed", "new_targets")
            }
        for group in groups(x, y, labels, prior, seen):
            counts[name][group].observe(labels, x, Winner(y, 1, 1))
    print("method group verified same targets verified2 same2 targets2")
    for name, parts in sorted(counts.items()):
        for group, result in parts.items():
            print(name, group, *result.report()[2:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["test"])
    run(parser.parse_args().split)
