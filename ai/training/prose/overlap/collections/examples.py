"""Trace examples where three positions distinguish two locally supported uses."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.collections.report import ACROSS, CROSS_CELLS
from ai.training.prose.overlap.collections.run import LINK
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import CUT

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer


def first(values: Answer) -> int:
    """Count simultaneous observations involving the first proposed Mass."""
    return sum((b & ACROSS.first).bit_count() for b in values)


def contrast(cells: Answer) -> None:
    """Identify every pair of visible positions contributing to an advantage."""
    for bit, (a, b, c) in enumerate(ACROSS.triples):
        if c == 5:
            x, y, u, v = ((mask >> bit) & 1 for mask in cells)
            if x + y != u + v:
                print("relative to", a - 5, b - 5, "assigned", x, y, "exchanged", u, v)


def examples(split: str, data: Paragraphs) -> None:
    """Take the first lexical win and loss with all local triples witnessed."""
    path = ROOT / "prose" / "overlap"
    work = path / "collections" / split
    cuts = list(read(CUT, path / "pairs" / split / "cuts"))
    starts = numbers(ROOT / "prose" / split / "starts")
    wanted = {(k, win) for k in (2, 3, 4) for win in (False, True)}
    masks = read(CROSS_CELLS, work / "cross.cells")
    for (k, i, j, _, lexical, _), cells in zip(
        read(LINK, work / "links"), masks, strict=True
    ):
        if not lexical or any(b & ACROSS.tight != ACROSS.tight for b in cells):
            continue
        actual, other = first(cells[:2]), first(cells[2:])
        key = k, actual > other
        if actual != other and key in wanted:
            wanted.remove(key)
            print("shared", k, "actual", actual, "exchanged", other)
            for cut in (i, j):
                rid, row = cuts[cut][:2]
                start = rid + row + 3 - starts[row]
                words = data.text(row).casefold().split()
                page = data.by_row(row)
                print("request", rid, page.title, page.url, page.revision_url)
                print(*words[start - 5 : start], "|", words[start])
            contrast(cells)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    with Paragraphs(args.split) as paragraphs:
        examples(args.split, paragraphs)
