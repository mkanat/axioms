"""Repeat both full Brown noun checks on the remaining document folds."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from typing import TYPE_CHECKING

from ai.training.voynich.construct.score import save

from .grade import HEADER, OUT, run

if TYPE_CHECKING:
    from ai.training.voynich.construct.score import Values


def repeat(panel: str) -> list[Values]:
    """Keep disjoint sampling confined to the original study."""
    rows, _ = run("large", panel)
    return [r for r in rows if r[3] != "disjoint"]


def main() -> None:
    """Keep these checks separate from the initial fold."""
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        results = pool.map(repeat, ("s1", "s2", "s3", "s4"))
        save(OUT / "extension.tsv", HEADER, (r for rows in results for r in rows))


if __name__ == "__main__":
    main()
