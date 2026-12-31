"""Explain changed pairings using only the alignment files, before address lookup."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import lines
from ai.training.editions.discover.multiple import distant
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule, importance
from ai.training.editions.unpaired.align.run import CORE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.discover.common import Positions, Words


class Change(NamedTuple):
    """Describe a pairing accepted in just one of two successive rounds."""

    stage: str
    event: str
    left: int
    right: int
    cause: str
    common: int
    narrow: int
    added: int
    distant: int


def eligible(x: Words, y: Words, path: Positions, narrow: set[str]) -> bool:
    """Both sides need two distinct uncommon words matched to uncommon words."""
    matches = [(x[i], y[j]) for i, j in path if x[i] in narrow and y[j] in narrow]
    return len({u for u, _ in matches}) >= 2 and len({v for _, v in matches}) >= 2


class Round(NamedTuple):
    """Keep the links used to select each inventory with the positions chosen."""

    name: str
    rule: Rule
    rows: dict[tuple[int, int], Positions]


class Texts(NamedTuple):
    """Replay comparisons on two independently sorted editions."""

    left: list[Words]
    right: list[Words]
    narrow: set[str]

    def explain(self, old: Round, new: Round, i: int, j: int) -> Change:
        """Determine what changed for this pair under a larger origin inventory."""
        x, y = self.left[i], self.right[j]
        before = old.rule.compare(x, y)
        after = new.rule.compare(x, y)
        if before.total != after.total or after.score < before.score:
            raise ValueError("An extra origin decreased the best score")
        earlier = eligible(x, y, before.path, self.narrow)
        later = eligible(x, y, after.path, self.narrow)
        if (i, j) in new.rows:
            if not later or after.path != new.rows[(i, j)]:
                raise ValueError("Failed to replay added pair")
            event = "gain"
            if not earlier:
                cause = "eligible"
            elif after.score > before.score:
                cause = "stronger"
            else:
                cause = "rival"
        else:
            if not earlier or before.path != old.rows[(i, j)]:
                raise ValueError("Failed to replay removed pair")
            event = "loss"
            cause = "displaced" if later else "ineligible"
        common = set(x) & set(y)
        added = {(x[u], y[v]) for u, v in after.path if x[u] != y[v]} - old.rule.links
        return Change(
            new.name,
            event,
            i,
            j,
            cause,
            len(common),
            len(common & self.narrow),
            len(added),
            sum(starmap(distant, added)),
        )


def changes(out: Path) -> Iterator[Change]:
    """Compare the old and new best paths for every added or lost pairing."""
    a, b = (lines(out / f"{side}.txt", "full", 0) for side in ("left", "right"))
    m, n = (Counter(w for r in rows for w in set(r)) for rows in (a, b))
    limit = max(len(a), len(b))
    texts = Texts(a, b, {w for w, f in (m | n).items() if f * 32 <= limit})
    weights = importance(a, b)

    def load(stage: str, rule: Rule) -> Round:
        path = out / f"{stage}.rows"
        return Round(stage, rule, {(i, j): p for i, j, p in associations(path)})

    old = load("first", Rule("literal", set(), *weights))
    for stage, name in (("second", "edge"), ("third", "again")):
        new = load(stage, Rule(name, read(out / f"{name}.words"), *weights))
        if not old.rule.links <= new.rule.links:
            raise ValueError("Lost an existing word link")
        for i, j in sorted(old.rows.keys() ^ new.rows.keys()):
            yield texts.explain(old, new, i, j)
        old = new


def compare(out: Path, legacy: Path) -> None:
    """Check the old BBE/YLT paths and links after changing independent orders."""
    for stage in CORE:
        paths = []
        for base, left, right in ((out, "left", "right"), (legacy, "bbe", "ylt")):
            x, y = (lines(base / f"{side}.txt", "full", 0) for side in (left, right))
            paths.append(
                Counter(
                    (x[i], y[j], p) for i, j, p in associations(base / f"{stage}.rows")
                )
            )
        if paths[0] != paths[1]:
            raise ValueError(f"Different selected texts or paths at {stage}")
    for name in (
        "edge",
        "again",
        "third",
        "topic",
        "opposite",
        "rotate",
        "divide",
        "unused",
    ):
        if read(out / f"{name}.words") != read(legacy / f"{name}.words"):
            raise ValueError(f"Different {name} links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--compare-bbe-ylt", type=Path)
    args = parser.parse_args()
    if args.compare_bbe_ylt:
        compare(args.out, args.compare_bbe_ylt)
    print(*Change._fields, sep="\t")
    for record in changes(args.out):
        print(*record, sep="\t")
