"""Extend the English word comparison to more documents, holding the test fixed."""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .data import MAIN
from .english import samples
from .existing import HEADERS, continuations
from .profile import funnel
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Rows
    from .score import Values


def english(i: int, panel: str, *, pooled: bool) -> tuple[Rows, Rows]:
    """Add the other samples only to the training inventory."""
    training, test = samples.divide(i, panel)
    if pooled:
        for j, group in enumerate(samples.samples()):
            if j != i:
                training.extend(row for item in group for row in item.matched)
    return training, test


def evaluate(job: tuple[int, str, bool]) -> tuple[list[Values], list[Values]]:
    """Score matched and enlarged training sets on the same held text."""
    i, panel, pooled = job
    training, test = english(i, panel, pooled=pooled)
    key = (
        f"brown{i}",
        panel,
        "pooled" if pooled else "matched",
        sum(map(len, training)),
    )
    known = {w for row in training for w in row}
    table: list[Values] = [(*key, *r) for r in funnel(training, test)]
    answers: list[Values] = [(*key, "word", *r) for r in continuations(training, test)]
    if not pooled:
        novel = {w for row in test for w in row} - known
        letters = continuations(
            list(map(tuple, sorted(known))), list(map(tuple, sorted(novel)))
        )
        answers.extend((*key, "letter", *r) for r in letters)
    return table, answers


def main() -> None:
    """Save the two word inventories separately for each set of test documents."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs = [
        (i, panel, pooled)
        for i in samples.SAMPLES
        for panel in MAIN
        for pooled in (False, True)
    ]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, jobs))
    key = "sample panel size words "
    save(
        args.out / "scale.tsv",
        key + "condition lines eight_plus",
        (r for a, _ in groups for r in a),
    )
    save(
        args.out / "scale-continuation.tsv",
        key + "level " + HEADERS["continuation"],
        (r for _, b in groups for r in b),
    )


if __name__ == "__main__":
    main()
