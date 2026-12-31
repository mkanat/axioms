"""Index existing writer replies and their agreed lengths, without any references."""

from __future__ import annotations

import argparse
import tempfile
from bisect import bisect_left
from collections import Counter
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import short
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.live.view import CACHE
from ai.training.prose.opening.interior.mutual.columns.run import records
from ai.training.prose.opening.interior.mutual.ledger import MISSING
from ai.training.prose.opening.interior.resolve.run import DEST
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Text, numbers

if TYPE_CHECKING:
    from ai.training.prose.opening.interior.mutual.ledger import Menu
    from ai.training.prose.opening.ledger import Tokens

WORK = CACHE / "rollout"
HERE = Path(__file__).parent
RECORD = Struct("<33I")


class Choice(NamedTuple):
    """The offer, support depth, and earliest outside reply sharing the prefix."""

    words: Tokens
    k: int = 0
    outside: Tokens = ()


def match(menu: Menu, words: Tokens, k: int) -> Tokens:
    """Demand exact disagreement at k+1 after partial agreement."""
    if k in {0, 6}:
        return (0,) * 6
    if 0 in words[:k]:
        raise ValueError("An earlier End would imply a complete match")
    at = MISSING
    best = ()
    for i in range(menu.h.a):
        v = menu.literal(i)
        if v.outside == MISSING or v.words[:k] != words[:k]:
            continue
        if v.words[k] == words[k]:
            raise ValueError("Shared proposal stopped prematurely")
        if v.outside < at:
            at, best = v.outside, v.words
    if at == MISSING:
        raise ValueError("Missing outside supporter")
    return best


def write(split: str) -> None:
    """Join frozen choices only after their controls agree."""
    WORK.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        path = Path(temp) / f"{split}.table"
        counts: Counter[tuple[int, int]] = Counter()
        with path.open("wb") as f:
            previous = -1
            for t, c, v in records(split):
                d = t.spellings()
                if c.number <= previous:
                    raise ValueError("Incorrect request order")
                previous = c.number
                a, b = c.depth, t.choices.outside
                x, y = v["joint"], d["prefix"]
                if a > b or (a == 0 and x != d["tie"]):
                    raise ValueError("Wrong agreed depth or fallback")
                row = RECORD.pack(
                    c.number,
                    a,
                    b,
                    *x,
                    *y,
                    *d["common"],
                    *match(t.menu, x, a),
                    *match(t.menu, y, b),
                )
                f.write(row)
                counts[(a, b)] += 1
        path.replace(WORK / path.name)
    print(split, counts.total(), "cuts")
    print("pair prefix count")
    for (a, b), n in sorted(counts.items()):
        print(a, b, n)


class Table:
    """Read a fixed record after locating its writing position."""

    def __init__(self, path: Path, width: int = 7) -> None:
        """Hold a strided view over the sorted keys."""
        self.raw = numbers(path)
        self.keys = self.raw[::width]
        self.width = width

    def get(self, i: int) -> Tokens:
        """Return an empty tuple when no override applies."""
        j = bisect_left(self.keys, i)
        if j == len(self.keys) or self.keys[j] != i:
            return ()
        start = self.width * j
        return tuple(self.raw[start + 1 : start + self.width])


class Answer(NamedTuple):
    """All requested writers at a single cut, with no reference data."""

    width: int
    sites: int
    double: bool
    options: dict[str, Choice]


def proposals(x: Tokens) -> dict[str, Choice]:
    """Unpack replies that could differ from both_tie at a double tie."""
    return {
        "pair": Choice(short(x[2:8]), x[0], short(x[20:26])),
        "prefix": Choice(short(x[8:14]), x[1], short(x[26:32])),
        "common": Choice(short(x[14:20])),
    }


class Writer:
    """Obtain any single recorded decision by address with no future lookups."""

    def __init__(self, split: str) -> None:
        """Use the literal addresses and sparse changes recorded before scoring."""
        src, opening, _ = directories("full")
        self.train = Text(src / "links" / "index").text
        self.one = numbers(src / "prose" / "literal" / f"{split}.one")
        self.edge = Table(opening / f"{split}.primary")
        self.column = Table(opening / f"{split}.column")
        self.both = Table(DEST / f"{split}.both_tie")
        self.extra = Table(WORK / f"{split}.table", RECORD.size // 4)

    def read(self, i: int) -> Answer:
        """Reconstruct the original training choices at one exact prefix."""
        q = i * 8

        def offer(origin: int) -> Tokens:
            return short(tuple(self.train[origin + 1 : origin + 7])) if origin else ()

        one = offer(self.one[q + 3])
        col = offer(self.one[q + 5])
        edge = short(self.edge.get(i)) or one
        switched = short(self.column.get(i)) or col
        both = Choice(short(self.both.get(i)) or one)
        extra = self.extra.get(i)
        options = {
            "one": Choice(one),
            "one_col": Choice(col),
            "edge": Choice(edge),
            "opening_col": Choice(switched),
            "both_tie": both,
        }
        if extra:
            options.update(proposals(extra))
        else:
            options.update(dict.fromkeys((*COMPARE, "common"), both))
        return Answer(self.one[q], self.one[q + 1], bool(extra), options)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
