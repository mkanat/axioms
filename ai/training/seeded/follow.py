"""Propose unseen followers without supplying answer choices."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from heapq import nlargest
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.seeded.run import load, paired, rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.seeded.run import PositionSets, Training

type Rankings = dict[str, Fraction]


def columns(bits: int) -> Iterator[int]:
    """Unpack occupied positions."""
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def support(rows: dict[str, list[int]], followers: set[str], prefix: str) -> Rankings:
    """Sum intersections and unions over distinct witnesses for each new follower."""
    counts: Counter[int] = Counter()
    for word in followers:
        counts.update(rows[word])
    total = counts.total()
    scores: Rankings = {}
    for word, cells in rows.items():
        if word == prefix or word in followers:
            continue
        common = sum(map(counts.__getitem__, cells))
        if common:
            union = total + len(followers) * len(cells) - common
            scores[word] = Fraction(common, union)
    return scores


def choose(scores: Rankings, k: int) -> Rankings:
    """Assign fractional credit at the cutoff, including all ties."""
    top = nlargest(k, scores.values())
    if not top:
        return {}
    threshold = top[-1]
    kept = {w: score for w, score in scores.items() if score >= threshold}
    share = Fraction(top.count(threshold), list(kept.values()).count(threshold))
    return {
        w: (share if score == threshold else Fraction(1)) for w, score in kept.items()
    }


def against_one(
    scores: Rankings, counts: Counter[str], available: set[str], gold: Counter[str]
) -> Fraction:
    """Compare the unchanged scores against each other eligible word in the count band."""
    bands: dict[int, list[Fraction]] = defaultdict(list)
    zero = Fraction()
    for w in available:
        bands[counts[w].bit_length()].append(scores.get(w, zero))
    points = Fraction()
    for x, n in gold.items():
        band = bands[counts[x].bit_length()]
        if x not in available or len(band) < 2:
            raise ValueError("Expected an eligible answer and a matched alternative")
        this = scores.get(x, zero)
        # The true answer occurs in band, so subtract one tie against itself.
        wins = sum(other < this for other in band)
        ties = band.count(this) - 1
        points += n * Fraction(2 * wins + ties, 2 * (len(band) - 1))
    return points


def rules(train: Training) -> Iterator[tuple[str, PositionSets]]:
    """Use the same word inventory and the same signed alignments as the pair test."""
    yield "Frequency", {}
    yield "Mass", train.literal
    for name, codes in train.choices().items():
        if name != "Size":
            moved = paired(train.literal, codes)
            yield name, {w: row | moved[w] for w, row in train.literal.items()}


def targets(
    train: Training, corpus: str, split: str, prefixes: list[str]
) -> dict[str, Counter[str]]:
    """Count every eligible test occurrence, separating new placements."""
    gold: dict[str, Counter[str]] = {p: Counter() for p in prefixes}
    total = eligible = 0
    for _, row in rows(corpus, split):
        for p, x in pairwise(row):
            if p in gold:
                total += 1
                if x != p and x in train.literal:
                    eligible += 1
                    if x not in train.after[p]:
                        gold[p][x] += 1
    print(
        total,
        "positions",
        eligible,
        "eligible",
        sum(c.total() for c in gold.values()),
        "new",
        sum(map(len, gold.values())),
        "distinct",
        flush=True,
    )
    return gold


def main() -> None:
    """Evaluate the most frequent eligible prefixes or inspect one proposal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--prompt")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    train = load(args.corpus)
    if args.prompt:
        if args.prompt not in train.literal:
            parser.error("Choose an unseeded alphabetic Mass seen 128 to 8191 times.")
        prefixes = [str(args.prompt)]
    else:
        prefixes = sorted(train.literal, key=lambda w: (-train.counts[w], w))[:256]
    gold = targets(train, args.corpus, args.split, prefixes) if not args.prompt else {}
    priors = {w: Fraction(train.counts[w]) for w in train.literal}
    for name, method in rules(train):
        positions = {w: list(columns(row)) for w, row in method.items()}
        points = {1: Fraction(), 5: Fraction()}
        distinct = points.copy()
        paired_credit = Fraction()
        for prefix in prefixes:
            seen = train.after[prefix]
            available = priors.keys() - seen - {prefix}
            if method:
                scores = support(positions, seen, prefix)
            else:
                scores = {w: priors[w] for w in available}
            if not args.prompt:
                paired_credit += against_one(
                    scores, train.counts, available, gold[prefix]
                )
            for k in (1, 5):
                picks = choose(scores, k)
                if args.prompt:
                    print(name, prefix, k, sorted(picks))
                    continue
                credit = sum(gold[prefix][x] * picks[x] for x in picks)
                points[k] += credit
                distinct[k] += sum(picks[x] for x in picks if gold[prefix][x])
                if args.trace:
                    print(name, prefix, k, credit, *sorted(picks))
        if not args.prompt:
            print(
                name,
                "total",
                points[1],
                points[5],
                "distinct",
                distinct[1],
                distinct[5],
                "against one",
                f"{float(paired_credit) / sum(c.total() for c in gold.values()):.2%}",
                flush=True,
            )


if __name__ == "__main__":
    main()
