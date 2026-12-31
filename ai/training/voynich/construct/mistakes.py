"""Test a single substitution with all word divisions hidden on both sides."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .data import END, START, windows
from .matrix import Matrix
from .score import RESULTS, save
from .stream import represent
from .uncertainty import groups, inputs, jobs, sites, substitutions

if TYPE_CHECKING:
    from .data import Line
    from .score import Values

FIELDS = "lines accepted single_site replacement unique_replacement detected unique_site recovered"


def change(row: Line, index: int, counts: Counter[str]) -> tuple[int, str]:
    """Choose an internal sign and a different training occurrence by fixed hashes."""
    pos = 1 + int.from_bytes(sha256(f"site/{index}".encode()).digest()) % (len(row) - 2)
    available = counts.total() - counts[row[pos]]
    if available == 0:
        raise ValueError("No different sign available")
    at = int.from_bytes(sha256(f"sign/{index}".encode()).digest()) % available
    for symbol, n in sorted(counts.items()):
        if symbol != row[pos]:
            if at < n:
                return pos, symbol
            at -= n
    raise ValueError("Missed a training occurrence")


def check(
    matrix: Matrix, row: Line, edit: tuple[int, str], triples: set[Line] | None
) -> Counter[str]:
    """Count alternatives for natural rejections separately from artificial mistakes."""
    possible = sites(matrix, row, triples)
    if possible is not None:
        n = sum(1 for _ in substitutions(matrix, row, possible, triples))
        return Counter(
            lines=1,
            single_site=int(bool(possible)),
            replacement=int(n > 0),
            unique_replacement=int(n == 1),
        )
    c = Counter(lines=1, accepted=1)
    pos, symbol = edit
    altered = (*row[:pos], symbol, *row[pos + 1 :])
    suspect = sites(matrix, altered, triples)
    if suspect is not None:
        choices = list(substitutions(matrix, altered, suspect, triples))
        if (pos, row[pos]) not in choices:
            raise ValueError("The admitted original disappeared")
        c.update(
            detected=1,
            unique_site=int(len({i for i, _ in choices}) == 1),
            recovered=int(len(choices) == 1),
        )
    return c


def evaluate(job: tuple[int, str]) -> list[Values]:
    """Remove all training and test spaces before measuring any positions."""
    sample, panel = job
    name = "eva" if sample < 0 else f"brown{sample}"
    raw, held, clear = inputs(sample, panel)
    train = [represent(r, "") for r in raw]
    counts = Counter(x for r in train for x in r)
    matrix = Matrix(train)
    local = {t for r in train for t in windows((START, *r, END), 3)}
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for index, (row, flag) in enumerate(zip(held, clear, strict=True)):
        if len(row) < 3:
            continue
        signs = represent(row, "")
        edit = change(signs, index, counts)
        for rule, triples in (("positions", None), ("plus-triples", local)):
            scores = check(matrix, signs, edit, triples)
            for label in groups(row, clear=flag):
                totals[(label, rule)].update(scores)
    return [
        (name, panel, *key, *(c[k] for k in FIELDS.split()))
        for key, c in sorted(totals.items())
    ]


def main() -> None:
    """Report natural rejection counts and sensitivity to an introduced change."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs()))
    save(
        args.out / "mistakes.tsv",
        "sample panel group rule " + FIELDS,
        (r for block in blocks for r in block),
    )


if __name__ == "__main__":
    main()
