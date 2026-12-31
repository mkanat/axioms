"""Select matched pairs of reciprocal spelling proposals from training alone."""

from __future__ import annotations

import argparse
import random
from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA
from ai.training.alternates.layout.observe import FOLDER
from ai.training.alternates.placement.offers import band
from ai.training.alternates.shared import collect, direct, masks
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.contrast import Pair
    from ai.training.alternates.placement.offers import Band

type Quartet = tuple[int, int, int, int]


def candidates() -> dict[int, int]:
    """Use two distinct training pages per order and a unique first choice both ways."""
    by_origin = {}
    with (FOLDER / "predictions").open(encoding="ascii") as f:
        for line in f:
            x, level, method, role, y, n, ties = map(int, line.split())
            if (level, method, role) == (1, 0, 0) and n >= 2 and ties == 1:
                by_origin[x] = y
    return by_origin


def assignments() -> list[Quartet]:
    """Align orientation by exposure bands, then swap the second members."""
    forms = registry()
    by_origin = candidates()
    groups: dict[tuple[Band, Band], list[Pair]] = defaultdict(list)
    for x, y in sorted(by_origin.items()):
        if x < y and by_origin.get(y) == x:
            a, b = band(forms[x]), band(forms[y])
            if a <= b:
                groups[(a, b)].append((x, y))
            else:
                groups[(b, a)].append((y, x))
    total = sum(len(g) for g in groups.values())
    rng = random.Random(137)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Fixed experimental pairing.
    questions = []
    for group in groups.values():
        rng.shuffle(group)
        for k in range(1, len(group), 2):
            x, y = group[k - 1]
            a, b = group[k]
            q = (x, y, a, b)
            if all(strict(forms[i], forms[j]) for i, j in combinations(q, 2)):
                questions.append(q)
    print(total, "mutual pairs", len(questions), "matched quartets")
    return questions


def prepare() -> None:
    """Remove any page containing two spellings from the quartet in any role."""
    questions = assignments()
    with (DATA / "partners.pairs").open("w", encoding="ascii") as f:
        for x, y in sorted(p for q in questions for p in combinations(sorted(q), 2)):
            print(x, y, file=f)
    collect(ARTICLES, DATA, "partners")
    joint = direct("partners")
    retained = 0
    with (FOLDER / "quartets").open("w", encoding="ascii") as f:
        for q in questions:
            skip = masks(tuple(sorted(q)), joint)
            if any(n.bit_count() > 32 for n in skip.values()):
                continue
            print(*q, *(skip[u] for u in q), file=f)
            retained += 1
    print(retained, "quartets with 32 isolated observations per spelling")


def rows() -> Iterator[tuple[Quartet, Quartet]]:
    """Keep the pairing hidden until all spelling measurements are available."""
    with (FOLDER / "quartets").open(encoding="ascii") as f:
        for line in f:
            x, y, u, v, a, b, c, d = map(int, line.split())
            yield (x, y, u, v), (a, b, c, d)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    prepare()
