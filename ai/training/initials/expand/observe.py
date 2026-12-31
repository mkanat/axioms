"""Find candidate longer Collections in the two adjacent orders of parentheses."""

from __future__ import annotations

import argparse
import re
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

ROOT = DEST.parent / "initials" / "expand"
CAPS = re.compile(r"[A-Z]{2,6}")
POSSIBLE = re.compile(rb"\( [A-Z]{2,6} \)|[A-Z]{2,6} \(")
EXTRA = 4
type Form = tuple[str, ...]


class Link(NamedTuple):
    """Record the shorter Mass and the precise span of the larger one."""

    at: int
    start: int
    stop: int

    def interval(self) -> tuple[int, int]:
        """Return the half-open interval including both forms and both marks."""
        if self.at < self.start:
            return self.at, self.stop + 1
        return self.start, self.at + 2


def spelled(words: Sequence[str], at: int, *, short_first: bool) -> Link | None:
    """Allow up to four intervening words with lowercase beginnings."""
    short = words[at]
    step = 1 if short_first else -1
    mark = at + step
    if (
        not 0 <= mark < len(words)
        or words[mark] != "("
        or (not short_first and (at + 1 >= len(words) or words[at + 1] != ")"))
    ):
        return None
    j = mark
    rest = EXTRA
    for i, letter in enumerate(short[::step]):
        j += step
        while i and rest and 0 <= j < len(words) and words[j][0].islower():
            if not words[j].isalpha():
                return None
            j += step
            rest -= 1
        if not 0 <= j < len(words) or words[j][0] != letter or not words[j].isalpha():
            return None
    if short_first:
        if j + 1 >= len(words) or words[j + 1] != ")":
            return None
        return Link(at, at + 2, j + 1)
    return Link(at, j, mark)


def links(words: Sequence[str]) -> Iterator[Link]:
    """Check both orientations independently, even when they overlap."""
    for j, x in enumerate(words):
        if CAPS.fullmatch(x):
            for direction in (False, True):
                hit = spelled(words, j, short_first=direction)
                if hit:
                    yield hit


def inventory(split: str) -> None:
    """Preserve a reference to every matched span and the original spelling."""
    ROOT.mkdir(parents=True, exist_ok=True)
    articles = Articles(split)
    stop = articles.rows[-1]
    amount = 0
    page = 0
    with (
        (DEST / (split + ".txt")).open("rb") as stream,
        (ROOT / (split + ".tsv")).open("w", encoding="utf-8") as out,
    ):
        for r, line in enumerate(stream):
            if r % 10_000_000 == 0:
                print(r, stop, amount, flush=True)
            if b" (" not in line or not POSSIBLE.search(line):
                continue
            words = line.decode().split()
            for hit in links(words):
                while articles.rows[page + 1] <= r:
                    page += 1
                form = " ".join(words[hit.start : hit.stop])
                out.write(
                    f"{page}\t{r}\t{hit.at}\t{hit.start}\t{hit.stop}\t{words[hit.at]}\t{form}\n"
                )
                amount += 1
    print(split, "links", amount, flush=True)


class Reference(NamedTuple):
    """Keep page and paragraph identifiers within the supplied split."""

    page: int
    row: int
    link: Link
    short: str
    spelling: str


def observed(split: str) -> Iterator[Reference]:
    """Read the linear scan in its original order."""
    with (ROOT / (split + ".tsv")).open(encoding="utf-8") as raw:
        for line in raw:
            p, r, i, a, b, x, s = line.rstrip("\n").split("\t")
            yield Reference(int(p), int(r), Link(int(i), int(a), int(b)), x, s)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["train", "dev", "test"])
    inventory(parser.parse_args().split)
