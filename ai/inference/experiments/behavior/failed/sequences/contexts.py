"""Deduce whole-sentence phrase effects from individual questions in related texts."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.sequences.audit import PHRASE, Query
from ai.inference.experiments.behavior.failed.sequences.order import triples
from ai.inference.experiments.behavior.failed.sequences.trial import exact, mask, sign

if TYPE_CHECKING:
    from collections.abc import Iterator


def members(pair: int) -> tuple[int, int]:
    """Return a pair as individual bits in textual order."""
    if pair.bit_count() != 2 or pair <= 0:
        raise ValueError("Expected a pair")
    first = pair & -pair
    return first, pair ^ first


def split(q: Query) -> Iterator[tuple[Query, Query]]:
    """Remove one member of the anchor, then the other in the shorter text."""
    m, x, y, z = q
    for i in members(x):
        yield Query(m, i, y, z), Query(m | i, x ^ i, y, z)


def moves(q: Query, via: int) -> tuple[Query, Query]:
    """Replace one member of the alternative at a time, deleting shared words."""
    m, x, y, z = q
    return (
        Query(m | (y & via), x, y & ~via, via & ~y),
        Query(m | (z & via), x, via & ~z, z & ~via),
    )


@lru_cache(maxsize=2048)
def paths(q: Query) -> tuple[tuple[Query, ...], ...]:
    """Enumerate shortest decompositions for a pair choosing two words or two pairs."""
    m, x, y, z = q
    if min(x, y, z) <= 0 or m < 0:
        raise ValueError("Use nonempty groups and a nonnegative mask")
    if m & (x | y | z) or x & (y | z) or y & z or not q.balanced():
        raise ValueError("Use disjoint groups with equal-sized alternatives")
    if y.bit_count() == 1:
        return tuple(split(q))
    via = [a | b for a, b in product(members(y), members(z))]
    proofs = set[tuple[Query, ...]]()
    for a, b in split(q):
        for u, v in product(via, repeat=2):
            proofs.add(tuple(sorted(moves(a, u) + moves(b, v))))
    for u in via:
        a, b = moves(q, u)
        for c, d in product(split(a), split(b)):
            proofs.add(tuple(sorted(c + d)))
    return tuple(sorted(proofs))


def deduce(q: Query, facts: dict[Query, int]) -> tuple[int, tuple[Query, ...]] | None:
    """Use only ternary individual answers. Require an unbroken chain."""
    for path in paths(q):
        directions = {facts.get(p) for p in path}
        if None not in directions and not {-1, 1} <= directions:
            return sign(sum(facts[p] for p in path)), path
    return None


def trial(n: int, scores: dict[int, int], size: int) -> Counter[str]:
    """Measure only individual answers before asking for any conclusions."""
    targets = [Query(0, mask(x), mask(y), mask(z)) for x, y, z in triples(n, size)]
    premises = {p for q in targets for path in paths(q) for p in path}
    if not all(p.individual() for p in premises):
        raise AssertionError("Only individual questions are allowed")
    facts = {p: sign(p.difference(scores)) for p in premises}
    predictions = [deduce(q, facts) for q in targets]
    counts = Counter[str]()
    counts["individual questions"] = len(facts)
    counts["phrase questions"] = len(targets)
    for q, proof in zip(targets, predictions, strict=True):
        if proof is None:
            continue
        answer, _ = proof
        if answer != sign(q.difference(scores)):
            raise AssertionError("The proof disagrees with the measurement")
        counts["deduced"] += 1
        if size == 1:
            a, b = members(q.x)
            if facts[Query(0, a, q.y, q.z)] * facts[Query(0, b, q.y, q.z)] < 0:
                counts["members disagree"] += 1
    return counts


def examples() -> None:
    """Show the two fox proofs and one case needing more information."""
    data = json.loads(
        Path(__file__).with_name("smol-fox.json").read_text(encoding="utf-8")
    )
    for ending in ("squirrel", "obscured", "jumped"):
        text = "the quick brown fox " + ending
        scores = exact(data[text])
        facts = {
            p: sign(p.difference(scores)) for proof in paths(PHRASE) for p in proof
        }
        result = deduce(PHRASE, facts)
        print(text)
        if result is None:
            print("Neither two-step proof settles it.")
            continue
        names = {1: "the", -1: "fox", 0: "tie"}
        answer, steps = result
        for q in steps:
            kept = " ".join(
                w for j, w in enumerate(text.split()) if not q.removed & (1 << j)
            )
            print(kept, "|", text.split()[q.x.bit_length() - 1], "->", names[facts[q]])
        print("Thus quick brown ->", names[answer])
        if sign(PHRASE.difference(scores)) != answer:
            raise AssertionError("The answer failed verification")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument(
        "--pairs",
        action="store_true",
        help="Check three pairs using data from interactions --contexts",
    )
    args = parser.parse_args()
    if not args.paths:
        examples()
    else:
        total = Counter[str]()
        for source in args.paths:
            counts = Counter[str]()
            for sentence, row in json.loads(source.read_text(encoding="utf-8")).items():
                n = len(sentence.split())
                if n >= 6:
                    counts.update(trial(n, exact(row), 2 if args.pairs else 1))
            print(source.stem, dict(counts))
            total.update(counts)
        print("All", dict(total))
