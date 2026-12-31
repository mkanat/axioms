"""Trace the sign variants where the Reverse reference starts with Order."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.initials.realign.cycle import observe
from ai.training.initials.realign.learn import HALVES
from ai.training.initials.realign.signs.compare import (
    DEST,
    HEADER,
    TRANSLATIONS,
    prepare,
    signs,
)
from ai.training.initials.realign.signs.score import witnesses

if TYPE_CHECKING:
    from ai.training.initials.realign.grid import Selection
    from ai.training.initials.realign.signs.score import Channels


def selected(labels: Channels, d: Selection) -> int:
    """Return the unique bounded width if it begins with the specified word."""
    words = d["prior"].split()
    widths = {len(m) for m in d["masks"].split()}
    matches = [
        n
        for n in widths
        if labels.get((int(d["fold"]) ^ 1, d["short"], " ".join(words[-n:])), 0) & 1
    ]
    return matches[0] if len(matches) == 1 and words[-matches[0]] == "Order" else 0


def changes() -> Selection:
    """Identify repeated names and the earliest loss in this panel."""
    labels = witnesses()
    counts: Counter[tuple[str, str, str]] = Counter()
    competing: Counter[tuple[str, str]] = Counter()
    first: Selection = {}
    with (DEST / "positions.tsv").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            if "Order" not in line:
                continue
            d = dict(zip(HEADER, line.rstrip("\n").split("\t"), strict=True))
            goal = selected(labels, d)
            if not goal:
                continue
            before = len(d["merged"]) == goal
            after = len(d["separate"]) == goal
            verdict = "same" if before == after else ("gain" if after else "loss")
            if before != after:
                other = d["separate"] if before else d["merged"]
                alt = " ".join(d["prior"].split()[-len(other) :])
                competing[(verdict, alt)] += 1
            if verdict == "loss" and not first:
                first = d
            counts[(d["short"], " ".join(d["prior"].split()[-goal:]), verdict)] += 1
    print("Order labels", counts.total())
    for key, n in counts.most_common():
        if key[-1] != "same":
            print(*key, n)
    for (direction, other), n in competing.most_common():
        print("alternative", direction, n, other)
    return first


def detail(d: Selection) -> None:
    """Trace permitted votes at the longest supported suffix, before and after marking."""
    group = HALVES[1 - int(d["fold"]) // 2]
    sources = prepare()
    bank = sources[group]
    key = signs(tuple(d["prior"].split()), bank.skip)
    options = tuple(d["masks"].split())
    print(
        "example",
        d["page"],
        d["row"],
        d["column"],
        d["short"],
        "source",
        group,
        "masks",
        *options,
    )
    for m, table in TRANSLATIONS.items():
        shape = key.translate(table)
        suffix, values = observe(bank.grids[m], shape, options)
        if bank.grids[m].decide(shape, options) != d[m]:
            raise ValueError("Changed decision")
        print(m, shape, suffix, values, d[m])


if __name__ == "__main__":
    detail(changes())
