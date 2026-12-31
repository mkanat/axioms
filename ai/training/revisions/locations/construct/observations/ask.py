"""Identify training questions from earlier words and already issued transfers."""

from __future__ import annotations

import argparse
import sys
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import DEST as LEADS
from ai.training.revisions.locations.construct import paths, write

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.write import Action

START = "START OF PARAGRAPH"
END = "END OF PARAGRAPH"
WIDTH = 4


def eligible(action: Action) -> Action:
    """Keep widths fixed before examining any training frequencies."""
    return tuple((g, span) for g, span in action if len(span) <= WIDTH)


def queries(words: list[str], x: Text, y: Text, action: Action) -> Iterator[str]:
    """Recover the source interval and one additional position on each side."""
    ids: dict[str, int] = {}
    if tuple(ids.setdefault(word, len(ids) + 1) for word in words) != x:
        raise ValueError("Earlier lookup disagrees with blinded source")
    if not eligible(action):
        return
    chain = paths.extremes(paths.levels(x, y), len(x), len(y))[0]
    if write.transfer(x, y, chain) != action:
        raise ValueError("Wrong primary action")
    paired = ((-1, -1), *chain, (len(x), len(y)))
    # Missing outer positions have no identity. The inner boundaries may
    # use Start or End even when the complete visible paragraph is empty.
    row = ["", START, *words, END, ""]
    for (a, b), (i, j) in pairwise(paired):
        if j != b + 1 or not 1 <= i - a - 1 <= WIDTH:
            continue
        yield "\t".join(
            (
                str(j),
                row[a + 1],
                row[a + 2],
                " ".join(words[a + 1 : i]),
                row[i + 2],
                row[i + 3],
            )
        )


def run(split: str) -> None:
    """Read only an earlier row address, blinded arrays and responses on standard input."""
    source = Articles(split)
    with (LEADS / f"{split}.txt").open(encoding="utf-8") as file:
        earlier = list(file)
    if len(earlier) != len(source):
        raise ValueError("Wrong earlier source size")
    for line in sys.stdin:
        coordinate, request, reply = line.split("\t")
        old = int(coordinate)
        primary = write.read(reply).choices()["primary"]
        if not eligible(primary):
            continue
        page = source.by_row(old)
        if page.first != old:
            raise ValueError("Expected the original first paragraph")
        words = earlier[page.number].split()
        for question in queries(words, *write.inputs(request), primary):
            print(question)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
