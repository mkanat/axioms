"""Look up six-token answers, proposals and opening Collections in every training paragraph."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.overlap import positions
from ai.training.recurrence.ledger import DATA, SOURCE, load, numbers, trials

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.recurrence.ledger import Seq, Trial
    from ai.training.recurrence.openings import Vocab


class Exposure(NamedTuple):
    """One training location for the exact sequence. Negative rows indicate absence."""

    lead: int
    offset: int
    paragraph: int
    start: int


def queries(t: Trial) -> Iterator[Seq]:
    """Check real replies only, omitting End and any truncated abstention."""
    yield t.visible[: int(t.data["w"])]
    # Every literal and fixed suffix answer without End is already observed.
    for a in (
        t.answer,
        *(
            t.replies[s]
            for s in ("move", "step", "after", "after_step", "base", "base_step")
        ),
    ):
        if len(a) == 6 and 0 not in a:
            yield a


def locate(
    table: Index,
    source: Vocab,
    seq: Seq,
    first: int,
) -> tuple[int, int]:
    """Match literally within one row, using the local Mass numbers."""
    here = table.encode([source.words[x] for x in seq])
    if min(here) <= 0:
        return -1, -1
    if len(here) < 3:
        # The overlap auditor uses short queries only for whole paragraphs.
        # Here an opening Mass anywhere in a training row is already known.
        found = table.witnesses(here, len(here))
        p = found[0] - len(here) + 1 if found else None
    else:
        p = next(positions(table, array("I", here)), None)
    if p is None:
        return -1, -1
    r = table.row(p)
    return first + r, p - table.starts[r]


def scan(
    v: Vocab, items: set[Seq], folder: Path, first: int
) -> dict[Seq, tuple[int, int]]:
    """Open only one index at once."""
    table = Index(folder)
    found = {}
    for z in sorted(items):
        p = locate(table, v, z, first)
        if p[0] >= 0:
            found[z] = p
    print(folder, len(items), len(found), flush=True)
    return found


def run(split: str) -> None:
    """Report prior exposure in the two nested English sources."""
    v = load(split)
    items = {q for t in trials(split, v) for q in queries(t)}
    leads = scan(v, items, SOURCE / "index", 0)
    full: dict[Seq, tuple[int, int]] = {}
    for part in shards():
        full.update(scan(v, items - full.keys(), part.directory, part.first))
    if leads.keys() - full.keys():
        msg = "The introductions must be present in the full training set"
        raise ValueError(msg)
    with (DATA / f"{split}.seen").open("w", encoding="utf-8") as f:
        for z in sorted(items):
            print(*leads.get(z, (-1, -1)), *full.get(z, (-1, -1)), *z, file=f)


def exposures(split: str) -> dict[Seq, Exposure]:
    """Load evidence with explicit negatives."""
    result = {}
    with (DATA / f"{split}.seen").open(encoding="utf-8") as f:
        for s in f:
            entries = numbers(s)
            result[entries[4:]] = Exposure(*entries[:4])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
