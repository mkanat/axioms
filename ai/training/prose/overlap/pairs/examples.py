"""Show the first matched order contrasts and four-Mass suffix exchanges."""

from __future__ import annotations

import argparse
from itertools import product
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.pairs.audit import FIELDS, read
from ai.training.prose.overlap.pairs.compare import (
    ACROSS,
    IDENTITY,
    ORDERS,
    PAIRS,
    add,
    score,
)
from ai.training.prose.overlap.pairs.prepare import CUT, EXCHANGE, SIX, TAGS

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.pairs.compare import Layout


def positions(mask: int) -> list[int]:
    """List supported offsets of the second Mass with respect to the first."""
    return [
        s * (d + 1)
        for d, s in product(range(5), (1, -1))
        if mask & (1 << (d + 5 * (s < 0)))
    ]


def missing(words: list[str], cells: Answer, layout: Layout) -> None:
    """Show an unsatisfied signed cell and the alternatives it admits."""
    for i, d in layout:
        available = positions(cells[i])
        if d not in available:
            a, b = PAIRS[i]
            print(words[b], "relative to", words[a], "needs", d, "has", available)


class Source:
    """Look up prose and attribution only after selecting an example by score."""

    def __init__(self, split: str, paragraphs: Paragraphs) -> None:
        """Open the constant arrays behind the development or test report."""
        self.work = ROOT / "prose" / "overlap" / "pairs" / split
        self.rows = paragraphs
        self.starts = numbers(ROOT / "prose" / split / "starts")
        self.tags = list(read(TAGS, self.work / "tags"))
        self.cuts = list(read(CUT, self.work / "cuts"))
        self.cells = list(read(FIELDS, self.work / "author.cells"))

    def show(self, i: int) -> list[str]:
        """Show both sides of the selected cut and its page revision."""
        rid, row = self.cuts[i][:2]
        stop = rid + row + 3 - self.starts[row]
        prose = self.rows.text(row).casefold().split()
        page = self.rows.by_row(row)
        print("request", rid, "row", row, page.title, page.url, page.revision_url)
        print(*prose[stop - 5 : stop], "|", *prose[stop : stop + 6])
        return prose[stop : stop + 6]

    def orders(self) -> None:
        """Compare adjacent-compatible orders with both separate totals maximal."""
        wanted = {(15, 14), (14, 15), (15, 15)}
        for i, reply in enumerate(read(SIX, self.work / "author")):
            if self.tags[i] != (1, 1, 1, 0) or len(set(reply)) < 6:
                continue
            cells = self.cells[i][:15]
            actual = score(cells, IDENTITY)
            if actual[1:4] != (5, 15, 15):
                continue
            for perm, layout in ORDERS[1:]:
                other = score(cells, layout)
                pair = (actual[0], other[0])
                if pair in wanted and other[1:4] == (5, 15, 15):
                    print("orders", *pair)
                    words = self.show(i)
                    print("alternative", words[0], *(words[j] for j in perm), words[5])
                    missing(words, cells, IDENTITY)
                    missing(words, cells, layout)
                    wanted.remove(pair)
            if not wanted:
                break

    def exchanges(self) -> None:
        """Show contrasting assignments with all but one origin identical."""
        wanted = {True, False}
        pairs = read(EXCHANGE, self.work / "exchanges")
        trial = read(FIELDS, self.work / "author.exchanges")
        for (k, i, j, _), cells in zip(pairs, trial, strict=True):
            if k != 4 or not self.tags[i] == self.tags[j] == (1, 1, 1, 0):
                continue
            a, b = self.cells[i][15:], self.cells[j][15:]
            actual = add(score(a, ACROSS), score(b, ACROSS))
            other = add(score(cells[:15], ACROSS), score(cells[15:], ACROSS))
            win = actual[0] > other[0]
            if win in wanted and actual[0] != other[0]:
                print("assignment", actual[0], "exchange", other[0])
                self.show(i)
                self.show(j)
                print("first positions relative to earliest origins")
                print("assigned", positions(a[0]), positions(b[0]))
                print("swapped", positions(cells[0]), positions(cells[15]))
                wanted.remove(win)
                if not wanted:
                    break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    with Paragraphs(args.split) as source:
        cases = Source(args.split, source)
        cases.orders()
        cases.exchanges()
