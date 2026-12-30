"""Compare component selection to Space AI's filter with the demo interpreter."""

from __future__ import annotations

# ruff: file-ignore[private-member-access]  # Compare the actual Space AI filter and demo.
from collections import defaultdict
from importlib import import_module
from pathlib import Path
from unittest.mock import patch


def verify(path: Path) -> None:
    """Check the five demo calls and two direct requests for facts without a solver."""
    words = import_module("space.words")
    demo = import_module("space.demo")
    exact = import_module("space.inference.exact")
    universe, labels = words.load()
    with path.open(encoding="utf-8") as source:
        groups = [int(x) for x in source.readline().split()]
    by_entity = dict(zip(universe.entities, groups, strict=True))
    rows = universe.decisions
    by_group: defaultdict[int, list[int]] = defaultdict(list)
    for i, d in enumerate(rows):
        g = by_entity[d.subject]
        if g != by_entity[d.first] or g != by_entity[d.second]:
            raise ValueError(i)
        by_group[g].append(i)
    select = exact._select_facts
    counts: list[int] = []

    def checked(decisions: list[object], asked: set[object]) -> object:
        selected = {by_entity[e] for e in asked}
        positions = sorted(i for g in selected for i in by_group[g])
        subset = select([decisions[i] for i in positions], asked)
        if subset != select(decisions, asked):
            raise ValueError("Selection mismatch")
        counts.append(len(positions))
        return subset

    with patch.object(exact, "_select_facts", checked):
        for q in demo._make_word_questions(labels):
            universe.forced(q)
    checked(rows, {labels[k] for k in ("cat", "dog", "man")})
    checked(rows, {labels[k] for k in ("cat", "dog", "ice cold")})
    print("Selected decisions", counts)
    if counts != [2, 2, 2, 2, 2, 34419, 34421]:
        raise ValueError(counts)


if __name__ == "__main__":
    import sys

    verify(Path(sys.argv[1]))
