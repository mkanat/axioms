"""Check that the selective return keeps unchanged replies and their evidence."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.pairs.audit import complete, read
from ai.training.prose.overlap.replies.exposure import replies
from ai.training.prose.overlap.replies.groups import directory, ledgers
from ai.training.prose.overlap.replies.stream import FIELDS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger

type Entry = tuple[int, Answer, int, int, Answer]


def evidence(
    source: Ledger, work: Path, positions: Iterator[int], hits: Iterator[Answer]
) -> Iterator[Entry]:
    """Attach training, earlier six and unsupplied piece locations in request order."""
    prior = iter(numbers(work / source.name / "earlier"))
    for rid, words in replies(source.path):
        trained = local = 0
        pieces: Answer = ()
        if complete(words):
            trained = next(positions)
            if not trained:
                local = next(prior)
                if not local:
                    pieces = next(hits)
        yield rid, words, trained, local, pieces
    if next(prior, None) is not None:
        raise ValueError("Unused earlier positions")


def methods(
    base: Path, split: str, batch: str
) -> Iterator[tuple[str, Iterator[Entry]]]:
    """Take the two return choices at the beginning of each group."""
    sources = ledgers(base, split, batch)
    work = directory(base, split, sources)
    positions = iter(numbers(work / "positions"))
    hits = iter(read(FIELDS, work / "hits"))
    for source in sources[:2]:
        yield source.name, evidence(source, work, positions, hits)
    if batch == "support" and (
        next(positions, None) is not None or next(hits, None) is not None
    ):
        raise ValueError("Unused selective evidence")


def check(base: Path, split: str) -> None:
    """Require the same proposal and every observed position at all retained cuts."""
    broad = methods(base, split, "primary")
    selective = methods(base, split, "support")
    print("original selected listed retained unsupplied retained_unsupplied")
    for (name, items), (subset, chosen) in zip(broad, selective, strict=True):
        current = next(chosen, None)
        listed = retained = unfamiliar = kept = 0
        for item in items:
            listed += 1
            unfamiliar += bool(item[-1])
            if current is None or item[0] < current[0]:
                continue
            if current != item:
                raise ValueError("Mismatch in proposal or earlier evidence")
            retained += 1
            kept += bool(item[-1])
            current = next(chosen, None)
        if current is not None:
            raise ValueError("Excess selective proposal")
        print(name, subset, listed, retained, unfamiliar, kept, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    check(ROOT / "prose", args.split)
