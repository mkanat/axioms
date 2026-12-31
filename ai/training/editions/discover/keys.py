"""Audit recovered training associations and transfer only after final predictions."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.bridges import HELPERS, read
from ai.training.editions.discover.common import OUT, PAIRS, PRIMARY, lines, pair
from ai.training.editions.discover.measure import ids
from ai.training.editions.discover.occurrences import associations

if TYPE_CHECKING:
    from ai.training.editions.discover.bridges import Pairs
    from ai.training.editions.discover.common import Words

type Uses = dict[str, set[int]]


def index(data: list[Words]) -> Uses:
    """Retain one entry per word and address."""
    result: Uses = defaultdict(set)
    for i, seq in enumerate(data):
        for w in seq:
            result[w].add(i)
    return result


@dataclass
class Positions:
    """Addresses and two sets of exclusive uses, for checking the links alone."""

    left: Uses
    right: Uses
    only_left: Uses
    only_right: Uses

    @classmethod
    def load(cls, split: str) -> Positions:
        """Re-attach source addresses at evaluation time."""
        a, b = (
            index(lines(DEST / f"{split}.{e}.txt", "full", 0)) for e in pair(PRIMARY)
        )
        return cls(
            a, b, {w: a[w] - b[w] for w in set(a)}, {w: b[w] - a[w] for w in set(b)}
        )

    def apart(self, x: str, y: str) -> bool:
        """Require no shared address anywhere, including nonexclusive appearances."""
        return self.left[x].isdisjoint(self.right[y])

    def score(self, edges: Pairs) -> tuple[int, int, int, int]:
        """Count each link once. Additionally count the number of row witnesses."""
        used = hits = total = 0
        for x, y in edges:
            if not self.left[x] or not self.right[y]:
                continue
            used += 1
            found = self.only_left[x] & self.only_right[y]
            hits += bool(found)
            total += len(found)
        return len(edges), used, hits, total


def check(key: str) -> None:
    """Compare the recovered pairs with equal original addresses."""
    train = OUT / key / "train"
    a, b = (
        ids(lines(DEST / f"train.{e}.txt", "full", 0), train / (e + ".txt"))
        for e in pair(key)
    )
    before: set[int] = set()
    for stage in ("first", "second", "third"):
        offered = {(a[i], b[j]) for i, j, _ in associations(train / (stage + ".rows"))}
        matched = {i for i, j in offered if i == j}
        print(
            key,
            stage,
            len(offered),
            len(matched),
            len(matched - before),
            len(before - matched),
        )
        before = matched


def transfer(split: str) -> None:
    """Check each kind of proposed link and the subset absent by true address."""
    prior = Positions.load("train")
    now = Positions.load(split)
    variants = (
        "gap_either",
        "edge_either",
        "topic_either",
        "gap_swap",
        "edge_swap",
        "gap_distinct",
        "edge",
        "again",
        "unused",
        "single",
    )
    train = OUT / PRIMARY / "train"
    for label in variants:
        links = read(train / (label + ".words"))
        unseen = {(x, y) for x, y in links if prior.apart(x, y)}
        print(label, *now.score(links), *now.score(unseen))
    for kind in ("gap", "edge"):
        base = read(train / (kind + "_either.words"))
        for change in ("via", "other", "novel", "twice"):
            links = read(train / (kind + "_" + change + ".words")) - base
            unseen = {(x, y) for x, y in links if prior.apart(x, y)}
            print(f"add_{kind}_{change}", *now.score(links), *now.score(unseen))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev", "test"))
    args = parser.parse_args()
    if args.split == "train":
        print("editions stage offered matched added lost")
        for version in (*PAIRS, *HELPERS):
            check(version)
    else:
        print("label all seen hits witnesses new new_seen new_hits new_witnesses")
        transfer(args.split)
