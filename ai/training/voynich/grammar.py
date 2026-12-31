"""Test observed Mobility on unseen Voynich folios."""

from __future__ import annotations

import re
import sys
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from .check import SHA, parse

if TYPE_CHECKING:
    from collections.abc import Iterator

type Line = tuple[str, ...]
type Inventory = set[Line]
type Scores = Counter[tuple[str, int]]
FOLDS = 5


def corpus(raw: bytes, *, split: bool) -> list[list[Line]]:
    """Group running text by folio, including all panels and both sides."""
    if sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected version")
    text = raw.decode("ascii")
    loci = re.findall(r"^<([^>]+\.[^>]+)>", text, re.MULTILINE)
    groups: list[list[Line]] = [[] for _ in range(FOLDS)]
    for name, (_, words) in zip(loci, parse(text, split=split), strict=True):
        if name.split(",")[1][1] == "P":
            folio = re.split(r"[rv]", name.split(".")[0])[0]
            fold = int(sha256(folio.encode()).hexdigest(), 16) % FOLDS
            groups[fold].append(tuple(words))
    return groups


def swaps(line: Line) -> Iterator[tuple[int, Line]]:
    """Swap distinct adjacent internal units, keeping both ends."""
    for i in range(1, len(line) - 2):
        if line[i] != line[i + 1]:
            yield i, (*line[:i], line[i + 1], line[i], *line[i + 2 :])


def vote(scores: Scores, label: str, a: int, b: int) -> None:
    """Only one supported order counts as a decision."""
    scores[(label, a - b)] += 1


def pieces(word: str) -> Line:
    """Keep extended signs intact."""
    return tuple(re.findall(r"@\d+;|.", word))


def runs(line: Line, n: int) -> Iterator[Line]:
    """All consecutive placements of an n-position pattern."""
    for i in range(len(line) - n + 1):
        yield line[i : i + n]


def spelling(train: list[Line], test: list[Line], scores: Scores) -> None:
    """Count each unseen spelling and internal swap once per fold."""
    known = {pieces(w) for line in train for w in line}
    unseen = {pieces(w) for line in test for w in line} - known
    for n in (2, 3):
        allowed = {p for w in known for p in runs(w, n)}
        for w in unseen:
            original = all(p in allowed for p in runs(w, n))
            for _, other in swaps(w):
                if other not in known:
                    vote(
                        scores,
                        f"spelling{n}",
                        original,
                        all(p in allowed for p in runs(other, n)),
                    )


def boundary(x: str, y: str, n: int) -> Line:
    """Align the last n symbols of x and first n of y around a space."""
    return (*pieces(x)[-n:], " ", *pieces(y)[:n])


def order(
    train: list[Line], test: list[Line], scores: Scores, *, control: bool
) -> None:
    """Compare both orders at interior sites under direct and inherited constraints."""
    pairs = {p for line in train for p in pairwise(line)}
    edges = {n: {boundary(x, y, n) for x, y in pairs} for n in (1, 2)}
    prefix = "shuffled-" if control else ""
    for line in test:
        for i, other in swaps(line):
            x, y = line[i : i + 2]
            vote(scores, prefix + "pair", (x, y) in pairs, (y, x) in pairs)
            if (x, y) in pairs or (y, x) in pairs:
                continue
            left, right = line[i - 1], line[i + 2]
            vote(
                scores,
                prefix + "outer",
                (left, x) in pairs and (y, right) in pairs,
                (left, y) in pairs and (x, right) in pairs,
            )
            for n, allowed in edges.items():
                vote(
                    scores,
                    prefix + f"edge{n}",
                    boundary(x, y, n) in allowed,
                    boundary(y, x, n) in allowed,
                )
                vote(
                    scores,
                    prefix + f"context{n}",
                    all(
                        boundary(a, b, n) in allowed
                        for a, b in pairwise(line[i - 1 : i + 3])
                    ),
                    all(
                        boundary(a, b, n) in allowed
                        for a, b in pairwise(other[i - 1 : i + 3])
                    ),
                )


def examples(lines: list[Line]) -> None:
    """Describe selected directed relationships and a within-line control."""
    words = [pieces(w) for line in lines for w in line]
    for a, b in (("q", "o"), ("n", "END")):
        after = Counter(
            y for word in words for x, y in pairwise((*word, "END")) if x == a
        )
        print(a, b, after[b], after.total())
    total = matches = other = other_matches = 0
    expected = 0.0
    for line in lines:
        interior = line[1:-1]
        if len(interior) < 2:
            continue
        starts = sum(w.startswith("q") for w in interior)
        expected += sum(
            starts - int(w.startswith("q")) for w in interior if w.endswith("y")
        ) / len(interior)
        for x, y in pairwise(interior):
            if x.endswith("y"):
                matches += int(y.startswith("q"))
                total += 1
            else:
                other_matches += int(y.startswith("q"))
                other += 1
    print(
        "y q",
        matches,
        total,
        "else",
        other_matches,
        other,
        "expected",
        round(expected, 2),
    )


def main(path: Path) -> None:
    """Print pooled decisions and per-fold margins."""
    for split in (True, False):
        groups = corpus(path.read_bytes(), split=split)
        print("split", split, "rows", list(map(len, groups)))
        examples([line for group in groups for line in group])
        results = []
        rng = Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible permutation control
        for fold, test in enumerate(groups):
            scores: Scores = Counter()
            train = [line for j, g in enumerate(groups) if j != fold for line in g]
            spelling(train, test, scores)
            order(train, test, scores, control=False)
            shuffled = []
            for line in test:
                middle = list(line[1:-1])
                rng.shuffle(middle)
                shuffled.append(
                    line[:1] + tuple(middle) + line[-1:] if len(line) > 1 else line
                )
            order(train, shuffled, scores, control=True)
            results.append(scores)
        for label in sorted({key for s in results for key, _ in s}):
            a, b, t = (sum(s[(label, i)] for s in results) for i in (1, -1, 0))
            print(
                label,
                a,
                b,
                t,
                round(a / (a + b), 3) if a + b else None,
                [s[(label, 1)] - s[(label, -1)] for s in results],
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
