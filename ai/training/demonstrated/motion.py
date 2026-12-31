"""Test where moving a word across a different Collection yields an attested alternative."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.tatoeba import DEST
from ai.training.demonstrated.alignment import OUT, align, ordered

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.demonstrated.alignment import Corpus, IDs, Pair, Text

WIDTH = 8


class Move(NamedTuple):
    """An observation of order freedom for a word against a Collection."""

    left: str
    mass: str
    over: Text
    right: str

    def relation(self) -> Pair:
        """Both directions of an exact change of order."""
        return ordered((self.mass, *self.over), (*self.over, self.mass))


def allowed(mass: str, over: Text) -> bool:
    """Require a minimal changed interval of words with the mover at one end."""
    return (
        mass.isalpha()
        and 1 <= len(over) <= WIDTH
        and over[0] != mass != over[-1]
        and all(w[0].isalpha() for w in over)
    )


def moves(x: Text, y: Text) -> Iterator[Move]:
    """Read rotations from a pair, retaining both explanations of a two-word swap."""
    i, a, b = align(x, y)
    if not a or len(a) != len(b):
        return
    left = x[i - 1] if i else ""
    right = x[i + len(a)] if i + len(a) < len(x) else ""
    for before, after in [(a, b), (b, a)]:
        mass = before[0]
        if (*before[1:], mass) == after and allowed(mass, before[1:]):
            yield Move(left, mass, before[1:], right)


def demonstrated(corpus: Corpus, links: Iterable[IDs]) -> set[Move]:
    """Start with supplied whole-utterance associations."""
    return {
        move
        for i, j in links
        for move in moves(corpus.rows[i].text, corpus.rows[j].text)
    }


def matching(rows: set[Text]) -> Iterator[Move]:
    """Find entire row pairs related by one rotation, independent of any labels."""
    for text in rows:
        for i, mover in enumerate(text):
            if not mover.isalpha() or i + 1 == len(text) or mover == text[i + 1]:
                continue
            for j in range(i + 1, min(len(text), i + WIDTH + 1)):
                if not text[j][0].isalpha():
                    break
                if text[j] == mover:
                    continue
                over = text[i + 1 : j + 1]
                if text[:i] + over + (mover,) + text[j + 1 :] in rows:
                    yield Move(
                        text[i - 1] if i else "",
                        mover,
                        over,
                        text[j + 1] if j + 1 < len(text) else "",
                    )


def english(*, exclude: bool) -> Index:
    """Read the full text or the same training split with CK removed."""
    source = OUT.parent / "utterances" / "others" if exclude else DEST
    return Index(source / "index")


def unlinked(index: Index, *, exclude: bool, build: bool) -> set[Move]:
    """Cache the independently observed rotations as plain text."""
    path = OUT / ("motions-others.tsv" if exclude else "motions.tsv")
    if build:
        words, text = index.words, index.text
        starts = index.starts
        rows = {
            tuple(words[t] for t in text[starts[i] : starts[i + 1] - 1])
            for i in range(len(starts) - 1)
        }
        observed = set(matching(rows))
        with path.open("w", encoding="utf-8") as out:
            for lft, word, block, rgt in sorted(observed):
                print(lft, word, " ".join(block), rgt, sep="\t", file=out)
        return observed
    with path.open(encoding="utf-8") as f:
        return {
            Move(lft, word, tuple(block.split()), rgt)
            for lft, word, block, rgt in (line.rstrip("\n").split("\t") for line in f)
        }


def main() -> None:
    """Build the independent observations before opening the held-out data."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for flag in (False, True):
        index = english(exclude=flag)
        found = unlinked(index, exclude=flag, build=args.build)
        print("CK removed", flag, "rotations", len(found), flush=True)


if __name__ == "__main__":
    main()
