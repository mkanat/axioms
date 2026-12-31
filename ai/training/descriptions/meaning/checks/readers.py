"""Export already-scored judgments for a separate check of frozen writing outputs."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.checks import (
    context,
    inventory,
    ratings,
    sample,
    uses,
)
from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.meaning.checks.comparisons import Pair

HEADER = "source target sample arm a b close same"


def row(
    pair: Pair, panel: str, arm: str, tag: str, letters: ratings.Ratings
) -> tuple[str, ...]:
    """Use only the first letter of each contextual code to assess Meaning."""
    a, b = (letters[(s, tag)] for s in sample.ROLES)
    result = ratings.both(a[0], b[0])
    return *pair, panel, arm, a, b, str(result.close), str(result.same)


def isolated(root: Path, matched: Path, drawn: Path) -> Iterator[tuple[str, ...]]:
    """Separate elected inventory members from both arms of the matched checks."""
    sample.verify(root / "inventory")
    proposals = {e.key: e for e in edges(root / "proposals.tsv")}
    assigned = inventory.unique(inventory.draw(inventory.pools(proposals.values())))
    orders = dict(inventory.packs(list(assigned.values())))
    population = ratings.by_packet(orders, drawn)
    for tag, pair in assigned.items():
        yield row(pair.key, "inventory", "P", tag, population)
    cases = {m.test.code: m.test for m in sample.rows(root, proposals) if m.read}
    queries = list(sample.items(cases.values()))
    choices = ratings.read(queries, matched)
    for q in queries:
        yield row(q.key, cases[q.test].role, q.side, q.tag, choices)


def passages(root: Path, replies: Path) -> Iterator[tuple[str, ...]]:
    """Reused judgments belong to both panels and have identical text and codes."""
    requests = context.available(root)
    trials = [q.test for q in context.panel(root) if requests[q.test.code].row >= 0]
    cards = list(context.items(trials))
    labels = ratings.read(cards, replies, uses.ALLOWED)
    for q in cards:
        item = requests[q.test]
        if item.disputed:
            yield row(q.key, "passage_disputed", q.side, q.tag, labels)
        if item.isolated:
            yield row(q.key, "passage_repeated", q.side, q.tag, labels)


def export(root: Path, matched: Path, drawn: Path, replies: Path) -> None:
    """Write a keyed file only after authorization to join the frozen experiments."""
    values = list(passages(root, replies))
    values.extend(isolated(root, matched, drawn))
    if len({r[:4] for r in values}) != len(values):
        raise ValueError("Pair repeated in the same sample and arm")
    sample.table(root / "readers.tsv", HEADER, sorted(values))
    print(Counter((r[2], r[3]) for r in values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--ratings", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--context", type=Path, required=True)
    args = parser.parse_args()
    export(args.root, args.ratings, args.inventory, args.context)
