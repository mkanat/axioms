"""Verify successful new exchanges using raw pages and a separate folded index."""

from __future__ import annotations

import argparse
import mmap
from array import array
from typing import TYPE_CHECKING

from ai.training.alternates.common import DATA
from ai.training.alternates.reversal.choices import answers
from ai.training.alternates.reversal.prepare import ROOT
from ai.training.alternates.terms import registry
from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs

if TYPE_CHECKING:
    from ai.training.alternates.terms import Term


def present(index: Index, left: str, right: str) -> bool:
    """Seek the last word of X, the mark and the first word of Y, then extend."""
    x, y = left.split(), right.split()
    codes = index.encode([*x, "(", *y, ")"])
    if min(codes) <= 0:
        return False
    p = len(x) + 1
    expected = array("I", codes)
    for stop in index.witnesses(codes[: p + 1], 3):
        begin = stop - p
        if begin >= 0 and index.text[begin : begin + len(codes)] == expected:
            return True
    return False


def novel(pairs: dict[int, int], forms: list[Term]) -> None:
    """Check one shard at a time, reading small position slices."""
    for shard in shards():
        index = Index(shard.directory)
        for table in (index.positions, index.text):
            if isinstance(table.obj, mmap.mmap):
                table.obj.madvise(mmap.MADV_RANDOM)
        for x, y in pairs.items():
            if present(index, forms[x].text, forms[y].text):
                raise ValueError("Previously observed completion")
        del index


def successes(forms: list[Term]) -> dict[int, int]:
    """Check the original-case held-out text and each winning prediction."""
    offers = answers()
    pairs = {}
    with Paragraphs("train") as corpus, (ROOT / "hits").open(encoding="utf-8") as f:
        for line in f:
            values = line.split("\t")
            if values[0] != "uses":
                continue
            x, y, row, page, mark = map(int, values[1:3] + values[5:8])
            if offers[x].direct.folded:
                continue
            if offers[x].y != y or corpus.by_row(row).page != page:
                raise ValueError("Mismatched article or offer")
            left, right = forms[x].text.split(), forms[y].text.split()
            tokens = corpus.text(row).split()
            if tokens[mark - len(left) : mark + len(right) + 2] != [
                *left,
                "(",
                *right,
                ")",
            ]:
                raise ValueError("Missing forward witness")
            pairs[x] = y
    return pairs


def source(pairs: dict[int, int], forms: list[Term]) -> None:
    """Find the raw supporting article in the opposite order."""
    train = Articles("train")
    found = set()
    with (
        (DATA / "layout/opposite").open(encoding="ascii") as f,
        (ROOT / "witnesses").open("w", encoding="utf-8") as out,
    ):
        for line in f:
            role, x, y, _, _, n, _ = map(int, line.split())
            if role == 0 or x not in pairs:
                continue
            page = train.at(n)
            target = f" {forms[y].text} ( {forms[x].text} ) "
            if pairs[x] != y:
                raise ValueError("Donor changed")
            for row, raw in enumerate(train.paragraphs(page), page.first):
                if target in " " + raw + " ":
                    print(
                        x,
                        y,
                        page.page,
                        row,
                        forms[x].text,
                        forms[y].text,
                        sep="\t",
                        file=out,
                    )
                    found.add(x)
                    break
    if found != set(pairs):
        raise ValueError("Missing reverse witness")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    terms = registry()
    winners = successes(terms)
    source(winners, terms)
    novel(winners, terms)
    print(len(winners), "new pairs verified in both orders")
