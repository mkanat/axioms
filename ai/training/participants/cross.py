"""Test predictions of a second written order on previously unpaired endpoints."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.participants.extract import OUT, ROOT
from ai.training.participants.positions import learn, observations, unordered

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions, Triple

type Inventory = dict[tuple[bytes, bytes, bytes], list[int]]


def records(p: Positions, source: str) -> Iterator[tuple[int, bool, Triple]]:
    """Skip endpoints aligned in WikiText even if their middle was different."""
    for row, (x, inside, y) in observations(OUT / f"{source}-train.tsv"):
        parsed = p.origin(inside)
        if parsed is None:
            continue
        wide, word = parsed
        if p.group(word) == "other" or unordered(x, y) in p.pairs:
            continue
        yield row, wide, (x, word, y)


def documents(source: str, rows: set[int]) -> dict[int, int]:
    """Distinguish document IDs, using the split groups for Tatoeba."""
    if source == "structured":
        return {i: i for i in rows}
    path = ROOT / source / ("train.groups" if source == "tatoeba" else "train.ids")
    with path.open("rb") as stream:
        return {
            i: int(value.removeprefix(b"pg"))
            for i, value in enumerate(stream)
            if i in rows
        }


def check(
    p: Positions,
    triple: Triple,
    short: Inventory,
    long: Inventory,
    docs: dict[int, int],
) -> Counter[str]:
    """Ask which of three edits also occurs naturally in this new text."""
    x, word, y = triple
    original = short[triple]
    seen = {docs[i] for i in original}
    counts: Counter[str] = Counter(n=1)
    for label, witness in [
        ("exchange", long.get((y, word, x))),
        ("interior", long.get((x, word, y))),
        ("swap", short.get((y, word, x))),
    ]:
        if witness:
            counts[label] += 1
            counts[label + "_diff"] += len(seen.union(docs[n] for n in witness)) >= 2
    if word.endswith(p.ending):
        counts["ending"] += 1
    return counts


def evaluate(p: Positions, source: str) -> None:
    """Report every eligible short triple, including those with no further use."""
    short: Inventory = defaultdict(list)
    long: Inventory = defaultdict(list)
    for row, wide, triple in records(p, source):
        (long if wide else short)[triple].append(row)
    print(source, "distinct", len(short), len(long), flush=True)
    docs = documents(
        source, {i for table in (short, long) for rows in table.values() for i in rows}
    )
    by: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    common: dict[str, Counter[bytes]] = defaultdict(Counter)
    for x, word, y in short:
        group = p.group(word)
        counts = check(p, (x, word, y), short, long, docs)
        for label in ("exchange", "interior"):
            if counts[label]:
                common[label][word] += 1
                common[label + "_left"][x] += 1
        for name, keep in [
            ("raw", True),
            ("role", not p.blocked(x)),
            ("opposite", not p.blocked(y)),
            ("both", not p.blocked(x) and not p.blocked(y)),
        ]:
            if keep:
                by[(name, group)].update(counts)
                by[(name, "total")].update(counts)
        for factor in [1, 5, 10, 20, 100]:
            if not p.blocked(x, factor):
                by[(f"factor_{factor}", "total")].update(counts)
    for label, stats in sorted(by.items()):
        print(source, *label, dict(stats))
    for name, values in sorted(common.items()):
        print(source, name, values.most_common(8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="+", choices=["structured", "tatoeba", "pg19"])
    positions = learn()
    for corpus in parser.parse_args().source:
        evaluate(positions, corpus)
