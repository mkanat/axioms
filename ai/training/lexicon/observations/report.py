"""Evaluate existing position proposals, using only the supplied dictionary fields."""

from __future__ import annotations

import argparse
from contextlib import redirect_stdout
from typing import TYPE_CHECKING

from ai.training.corpus.entries.lookup import connect
from ai.training.lexicon.observations import passes, quartets, sources, transfer
from ai.training.lexicon.observations.derive import OUT
from ai.training.lexicon.observations.labels import extract, vocabulary

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.lexicon.observations.labels import Labels


def readings(labels: Labels) -> None:
    """Load the fixed anonymous replies and ensure the original displays agree."""
    transfer.uses(labels, transfer.judgments())


METHODS: dict[str, Callable[[Labels], None]] = {
    "fixed": quartets.fixed,
    "full": quartets.full,
    "ranked": sources.ranked,
    "changes": sources.changes,
    "halves": sources.halves,
    "passes": passes.run,
    "readings": readings,
    "placements": transfer.placements,
}


def main() -> None:
    """Save tables under ignored scratch space for comparison with the reports."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only", nargs="+", choices=list(METHODS), default=list(METHODS)
    )
    modes = parser.parse_args().only
    words = vocabulary()
    with connect() as db:
        labels = extract(db, words)
    print(
        len(words),
        "requested spellings",
        len(labels.parts),
        "with unmarked entries",
        flush=True,
    )
    for mode in modes:
        name = OUT / f"{mode}.txt"
        with name.open("w", encoding="utf-8") as f, redirect_stdout(f):
            METHODS[mode](labels)
        print(name, flush=True)


if __name__ == "__main__":
    main()
