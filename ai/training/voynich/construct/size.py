"""Measure coverage of the observed grammar as training grows by folios."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .data import MAIN, SOURCE, Text, divide, lines
from .english import samples
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Rows
    from .score import Values

STEPS = (1, 2, 4, 6, 7, 8)
SEEDS = range(4)
CORPORA = ("eva", *(f"brown{i}" for i in samples.SAMPLES))


def data(name: str, panel: str) -> tuple[dict[str, Rows], Rows]:
    """Use precisely the same folio group sizes for each comparison."""
    a, b = divide(SOURCE, panel)
    train, held = (
        (lines(a), lines(b)) if name == "eva" else samples.divide(int(name[-1]), panel)
    )
    if list(map(len, held)) != [len(r.line) for r in b]:
        raise ValueError("Unmatched test lengths")
    groups: dict[str, Rows] = defaultdict(list)
    for r, row in zip(a, train, strict=True):
        if len(r.line) != len(row):
            raise ValueError("Unmatched training lengths")
        unit = "f85" if r.folio in {"f85", "f86", "fRos"} else r.folio
        groups[unit].append(row)
    return groups, held


def coverage(rows: Rows, held: Rows, unseen: set[str]) -> Values:
    """Evaluate the fixed test units, including every partially or wholly unknown row."""
    training = Text(rows)
    matrix = Matrix(rows)
    words = Counter(w for r in held for w in r)
    targets = [r for r in held if len(r) >= 3]
    return (
        training.words.total(),
        len(training.words),
        words.total(),
        sum(n for w, n in words.items() if w in training.words),
        len(words),
        len(words.keys() & training.words.keys()),
        len(unseen),
        sum(training.fits_word(w) for w in unseen),
        len(targets),
        sum(training.words.keys() >= set(r) for r in targets),
        sum(all(e in training.pairs for e in pairwise(r)) for r in targets),
        sum(matrix.accepts(r) for r in targets),
    )


def curves(name: str, panel: str) -> Iterator[Values]:
    """Use four nested orders. The largest point is always the full training set."""
    groups, held = data(name, panel)
    known = {w for rows in groups.values() for r in rows for w in r}
    unseen = {w for r in held for w in r} - known
    full = coverage([r for rows in groups.values() for r in rows], held, unseen)
    for seed in SEEDS:
        order = sorted(
            groups, key=lambda f: sha256(f"size/{seed}/{f}".encode()).digest()
        )
        previous = (0,) * len(full)
        for k in STEPS:
            count = (len(groups) * k + 7) // 8
            rows = [r for f in order[:count] for r in groups[f]]
            values = full if k == 8 else coverage(rows, held, unseen)
            if any(int(x) < y for x, y in zip(values, previous, strict=True)):
                raise ValueError("An additional observation removed an admitted item")
            yield (name, panel, seed, k, count, *values)
            previous = tuple(map(int, values))


def evaluate(job: tuple[str, str]) -> list[Values]:
    """Evaluate one fold."""
    return list(curves(*job))


def main() -> None:
    """Keep raw numerators for each size and order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs = [(name, p) for name in CORPORA for p in MAIN]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    save(
        args.out / "growth.tsv",
        "corpus panel seed eighths groups train_words train_types tokens known_tokens types known_types novel accepted_spellings lines vocabulary contacts positions",
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
