"""Require independent sources for each position used to admit a held string."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import END, SOURCE, START, divide, windows
from .score import RESULTS, save
from .stream import represent
from .uncertainty import inputs, jobs

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Rows
    from .score import Values

type Pair = tuple[str, int, str]
type Sources = dict[str, Rows]


def pairs(r: Line) -> Iterator[Pair]:
    """Return positive distances. Every negative distance has its converse."""
    m = (START, *r, END)
    for i, x in enumerate(m):
        for j in range(i + 1, len(m)):
            yield x, j - i, m[j]


def units(rows: Rows, level: str) -> Rows:
    """Open Collections at the three existing resolutions."""
    if level == "word":
        return rows
    if level == "spelling":
        return sorted({pieces(w) for row in rows for w in row})
    if level == "unspaced":
        return [represent(row, "") for row in rows]
    raise ValueError(level)


def support(sources: Sources, held: Rows, level: str) -> Iterator[Values]:
    """Count a fact once per source, even when repeated on several lines."""
    positions: Counter[Pair] = Counter()
    triples: Counter[Line] = Counter()
    known: set[Line] = set()
    for rows in sources.values():
        data = units(rows, level)
        if level == "spelling":
            known.update(data)
        positions.update({p for r in data for p in pairs(r)})
        triples.update({t for r in data for t in windows((START, *r, END), 3)})
    targets = (
        sorted(set(units(held, level)) - known)
        if level == "spelling"
        else units([r for r in held if len(r) >= 3], level)
    )
    counts: dict[str, Counter[int]] = {
        "positions": Counter(),
        "plus-triples": Counter(),
    }
    for r in targets:
        n = min(positions[p] for p in pairs(r))
        joint = min(triples[t] for t in windows((START, *r, END), 3))
        counts["positions"][n] += 1
        counts["plus-triples"][min(n, joint)] += 1
    for rule, c in counts.items():
        yield (
            level,
            rule,
            len(sources),
            len(targets),
            len(targets) - c[0],
            len(targets) - c[0] - c[1],
        )


def evaluate(job: tuple[int, str]) -> list[Values]:
    """Use the same source identity as in the original fold assignment."""
    i, panel = job
    records, _ = divide(SOURCE, panel)
    training, held, _ = inputs(i, panel)
    sources: Sources = defaultdict(list)
    for rec, r in zip(records, training, strict=True):
        group = "f85" if rec.folio in {"f85", "f86", "fRos"} else rec.folio
        sources[group].append(r)
    sample = "eva" if i < 0 else f"brown{i}"
    return [
        (sample, panel, *r)
        for level in ("spelling", "unspaced", "word")
        for r in support(sources, held, level)
    ]


def main() -> None:
    """Check the loss of any one training folio on the same target strings."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs()))
    save(
        args.out / "witnesses.tsv",
        "sample panel level rule training_sources cases accepted independent",
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
