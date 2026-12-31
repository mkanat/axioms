"""Verify the original placements, absence in training and individual votes."""

from __future__ import annotations

import argparse
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.contrasts.run import OUT
from ai.training.phrasing.contrasts.score import sample, tally
from ai.training.phrasing.evidence import EARLY
from ai.training.phrasing.placements import similar

if TYPE_CHECKING:
    from ai.training.phrasing.contrasts.score import Choice


def check_source(t: Choice, lines: dict[int, str]) -> None:
    """Match the recorded triple and full title at the observed position."""
    row, key = t
    start = int(key["at"])
    text = lines[int(key["row"])].casefold().split()
    prefix = row["phrase"].split()
    answer = key["heading"].split()
    if text[start - 3 : start + len(answer)] != prefix + answer:
        raise ValueError("Wrong test article or position")


def verify(book: Corpus, t: Choice) -> tuple[set[str], set[str]]:
    """Verify an answer and display the terms actually making the comparison."""
    row, key = t
    table = book.table
    prefix = row["phrase"].split()
    names = [row[k] for k in ("a", "b")]
    a, b = [x.split() for x in names]
    if set(a).intersection(b) or len(a) != len(b):
        raise ValueError("Unmatched names")
    f, g = [table.frequency(table.ids[w[-1]]) for w in (a, b)]
    if max(f, g) > 4 * min(f, g):
        raise ValueError("Endpoint mismatch")
    if any(table.contains(table.encode(prefix + w)) for w in (a, b)):
        raise ValueError("Whole placement in training")
    terms = set(row["words"].split())
    if any(similar(w, x) for w in terms for x in prefix + a + b):
        raise ValueError("Unfiltered description")
    opening = [
        {table.words[x] for x in book.text(book.pages[name])[:EARLY]} for name in names
    ]
    left, right = [terms.intersection(o) for o in opening]
    if len(left) - len(right) != int(row["inferred"]):
        raise ValueError("Different scores")
    return (left, right) if names[0] == key["heading"] else (right, left)


def overlap() -> None:
    """Count identical placements and pairs ignoring order within each pair."""
    later = sample(OUT / "structured-test")
    earlier = sample(OUT / "encyclopedia-test")

    def item(t: Choice) -> tuple[str, str]:
        return t.key["phrase"], t.key["heading"]

    occupied = set(map(item, later))
    pairs = {frozenset(map(item, g)) for g in batched(later, 2)}
    same = sum(frozenset(map(item, g)) in pairs for g in batched(earlier, 2))
    print(
        "repeated placements", sum(item(t) in occupied for t in earlier), "pairs", same
    )
    separate = [
        x
        for g in batched(earlier, 2)
        if all(item(t) not in occupied for t in g)
        for x in g
    ]
    for key in ("inferred", "rotated"):
        print("other placements", len(separate) // 2, key, dict(tally(separate, key)))


def audit(source: str, split: str) -> None:
    """Locate wins requiring actual differences between the two descriptions."""
    items = sample(OUT / f"{source}-{split}")
    wanted = {int(t.key["row"]) for t in items}
    folder = ROOT / source
    with (folder / f"{split}.txt").open(encoding="utf-8") as stream:
        lines = {i: text for i, text in enumerate(stream) if i in wanted}
    book = Corpus(folder)
    good = bad = 0
    for block in batched(items, 2):
        for t in block:
            check_source(t, lines)
        votes = [verify(book, t) for t in block]
        if all(t.sign("less_common") > 0 and not t.sign("visible") for t in block):
            good += 1
            if good <= 4:
                for t, (left, right) in zip(block, votes, strict=True):
                    print("both", t.key, sorted(left), sorted(right))
        if all(t.sign("inferred") < 0 for t in block):
            bad += 1
            if bad <= 2:
                for t, (left, right) in zip(block, votes, strict=True):
                    print("reversed", t.key, sorted(left), sorted(right))
    print("verified", len(items), "positions", good, "less common with visible ties")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--overlap", action="store_true")
    args = parser.parse_args()
    if args.overlap:
        overlap()
    else:
        audit(args.source, args.split)
