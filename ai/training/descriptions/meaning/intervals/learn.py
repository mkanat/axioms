"""Retain observed contents of the interval between two nominated ends."""

from __future__ import annotations

import argparse
import struct
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.replay import stream, words
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import text_table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.meaning.replay import Phrase
    from ai.training.descriptions.meaning.write.score import Table

ROLE = struct.Struct("<16I")
EXAMPLE = struct.Struct("<58I32b")
BALLOTS = {"main": 4, "direct": 1, "joint": 16}


def folder(*, pilot: bool) -> Path:
    """Use the same article partition and selection of training examples as writing."""
    return WORK / "intervals" / ("dev" if pilot else "train")


class Arrangement(NamedTuple):
    """Ordered intervals and positions in the earlier reciprocal election."""

    x: Phrase
    y: Phrase
    dx: int
    dy: int

    @classmethod
    def parse(cls, row: Phrase) -> Arrangement:
        """Reverse the finite enumeration of the two signed distances."""
        shape = row[11]
        dx = (1 + shape % 4) * (-1 if shape % 8 < 4 else 1)
        return cls(words(row[:3]), words(row[3:6]), dx, -1 if shape < 8 else 1)

    def observe(self, e: Phrase, letters: bytes) -> tuple[int, Phrase] | None:
        """Test the elected endpoints, then read only intervening positions."""
        j = e[8] - 1 if self.dy > 0 else e[8] + len(self.y)
        if not 0 <= j < e[9] or e[58 + j] != -self.dx:
            return None
        short = e[26 : 26 + e[9]]
        k = short[j]
        if letters[k] < 2 or short.count(k) != 1:
            return None
        n = abs(self.dx) - 1
        near = e[10:18] if self.dx > 0 else e[18:26]
        if near[n] != k:
            raise ValueError("The offset and the donor words disagree")
        gap = near[:n]
        return k, gap[::-1] if self.dx > 0 else gap


class Site(NamedTuple):
    """One unique site in one earlier article, with exact identity retained."""

    origin: Arrangement
    k: int
    gap: Phrase
    page: int


def roles(examples: Path) -> dict[str, dict[Arrangement, tuple[int, int]]]:
    """Exclude adjacent endpoints from learning in this experiment."""
    selected: dict[str, dict[Arrangement, tuple[int, int]]] = defaultdict(dict)
    for row in stream(examples / "entries", ROLE):
        position = Arrangement.parse(row)
        n, total = row[12], row[13] + row[14]
        if abs(position.dx) < 2 or n * 128 < total:
            continue
        for method, bit in BALLOTS.items():
            if row[6] & bit:
                selected[method][position] = (n, total)
    return selected


def examples_at(bank: Path, examples: Path, choices: set[Arrangement]) -> list[Site]:
    """Require the same prior election and a unique Mass on both sides."""
    letters = (bank / "letters").read_bytes()
    keep: dict[tuple[Phrase, Phrase], list[Arrangement]] = defaultdict(list)
    for x in sorted(choices):
        keep[(x.x, x.y)].append(x)
    observed = []
    for row in stream(examples / "examples", EXAMPLE):
        pair = words(row[:3]), words(row[3:6])
        for choice in keep.get(pair, ()):
            if found := choice.observe(row, letters):
                k, gap = found
                observed.append(Site(choice, k, gap, row[6]))
    return observed


def save(bank: Path, examples: Path, destination: Path) -> None:
    """Publish the eligible roles and observed content without requesting new articles."""
    books = roles(examples)
    choices = {x for book in books.values() for x in book}
    sites = examples_at(bank, examples, choices)
    wanted = {word for site in sites for word in (*site.gap, site.k)}
    wanted.update(word for pos in choices for word in (*pos.x, *pos.y))
    with (bank / "words").open(encoding="utf-8") as f:
        names = {i: s.rstrip("\n") for i, s in enumerate(f) if i in wanted}

    def show(tokens: Phrase) -> str:
        return " ".join(names[w] for w in tokens)

    def coordinates(a: Arrangement) -> dict[str, str | int]:
        return {"x": show(a.x), "y": show(a.y), "dx": a.dx, "dy": a.dy}

    inventory: Table = [
        {"method": name, **coordinates(pos), "n": n, "exposure": e}
        for name, pairs in sorted(books.items())
        for pos, (n, e) in sorted(pairs.items())
    ]
    observations: Table = [
        {**coordinates(t.origin), "k": names[t.k], "gap": show(t.gap), "page": t.page}
        for t in sites
    ]
    text_table(destination / "roles.tsv", inventory)
    text_table(destination / "sites.tsv", observations)
    print(len(choices), "eligible displacements and", len(sites), "sites")


def main() -> None:
    """Use only observations available to the first writer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    save(source(pilot=args.pilot), output(pilot=args.pilot), folder(pilot=args.pilot))


if __name__ == "__main__":
    main()
