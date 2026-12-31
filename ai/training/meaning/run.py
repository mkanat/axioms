"""Compare proposed Meaning decisions against positions observed in English."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
from sys import intern
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from collections.abc import Set as AbstractSet

type Column = tuple[str, int]
type Occurrence = tuple[list[str], int]
type Probe = tuple[str, list[str]]
type Results = defaultdict[str, Counter[int]]


def probes(name: str = "probes.txt") -> list[Probe]:
    """Keep evaluation judgments separate from training."""
    text = Path(__file__).with_name(name).read_text(encoding="utf-8")
    parsed: list[Probe] = []
    for line in text.splitlines():
        if line:
            group, *words = line.split()
            parsed.append((group, words))
    return parsed


@dataclass
class Row:
    """Observed signed positions and simultaneous two-origin observations."""

    mass: str
    count: int
    full: Counter[Column]
    origins: Counter[str]
    adjacent: Counter[Column]
    neighbors: Counter[str]
    narrow: set[Column]
    frames: Counter[tuple[str, str]]


@dataclass(frozen=True)
class Control:
    """Optional ablations, applied symmetrically to all members of a quartet."""

    apart: bool = False
    equal: int | None = None
    rematch: int | None = None
    shared: bool = False


def generator(seed: int, mass: str = "") -> Random:
    """Keep each control reproducible, including across repeated probe words."""
    return Random(f"{seed}:{mass}" if mass else seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - experimental control


def frame(use: Occurrence) -> tuple[str, str] | None:
    """Identify the two immediate origins when both are present."""
    words, i = use
    if 0 < i < len(words) - 1:
        return words[i - 1], words[i + 1]
    return None


class Corpus:
    """Index only the requested rows, but measure column widths on all symbols."""

    def __init__(self, lines: Iterable[str], wanted: set[str], seed: int | None = None):
        """Read the sentences, optionally shuffling within each one."""
        observations: defaultdict[str, list[Occurrence]] = defaultdict(list)
        occupants: defaultdict[Column, set[str]] = defaultdict(set)
        shuffle = generator(seed).shuffle if seed is not None else None
        for line in lines:
            words = [intern(w) for w in line.casefold().split()]
            if shuffle:
                shuffle(words)
            for i, word in enumerate(words):
                if word in wanted:
                    observations[word].append((words, i))
                if i:
                    left = words[i - 1]
                    occupants[(left, 1)].add(word)
                    occupants[(word, -1)].add(left)
        self.observations = observations
        self.narrow = {c for c, words in occupants.items() if 2 <= len(words) <= 32}

    def common_frames(self, words: list[str]) -> set[tuple[str, str]]:
        """Find two-origin positions actually occupied by all probe members."""
        frames = [
            {f for use in self.observations[w] if (f := frame(use)) is not None}
            for w in words
        ]
        return set.intersection(*frames)

    def rows(self, words: list[str], control: Control) -> list[Row]:
        """Select observations for each word, skipping unmatched probes if requested."""
        common = self.common_frames(words) if control.shared else set()
        if control.shared and not common:
            return []
        limit = min(len(self.observations[w]) for w in words)
        result: list[Row] = []
        for mass in words:
            uses = self.observations[mass]
            if common:
                uses = [pair for pair in uses if frame(pair) not in common]
            if control.apart:
                other = set(words) - {mass}
                uses = [pair for pair in uses if other.isdisjoint(pair[0])]
            if control.equal is not None:
                uses = generator(control.equal, mass).sample(uses, limit)
            result.append(self.row(mass, uses, control.rematch))
        return result

    def row(self, mass: str, uses: list[Occurrence], rematch: int | None) -> Row:
        """Record single and joint observations, optionally re-pairing endpoints."""
        full: Counter[Column] = Counter()
        origins: Counter[str] = Counter()
        neighbors: Counter[str] = Counter()
        left: list[str] = []
        right: list[str] = []
        for use in uses:
            words, i = use
            full.update((w, i - j) for j, w in enumerate(words) if j != i)
            origins.update({w for j, w in enumerate(words) if j != i})
            neighbors.update({words[j] for j in (i - 1, i + 1) if 0 <= j < len(words)})
            if endpoints := frame(use):
                left.append(endpoints[0])
                right.append(endpoints[1])
        if rematch is not None:
            generator(rematch, mass).shuffle(right)
        frames = Counter(zip(left, right, strict=True))
        adjacent = Counter({c: n for c, n in full.items() if abs(c[1]) == 1})
        return Row(
            mass,
            len(uses),
            full,
            origins,
            adjacent,
            neighbors,
            adjacent.keys() & self.narrow,
            frames,
        )


def overlap[T](a: AbstractSet[T], b: AbstractSet[T]) -> Fraction:
    """Fraction of the union of two observations that both support."""
    shared = len(a & b)
    return Fraction(shared, len(a) + len(b) - shared or 1)


def product_size(columns: AbstractSet[Column]) -> int:
    """Count the frames implied if positions could combine freely."""
    left = sum(d == 1 for _, d in columns)
    return left * (len(columns) - left)


def scores(a: Row, b: Row) -> dict[str, Fraction]:
    """Measure shared observations for these two Masses, without label access."""
    shared = product_size(a.adjacent.keys() & b.adjacent.keys())
    union = product_size(a.adjacent.keys()) + product_size(b.adjacent.keys()) - shared
    # Normally equal by M(a,b) = -M(b,a). Average when downsampling separately.
    direct = sum(w == b.mass for w, _ in a.full) + sum(w == a.mass for w, _ in b.full)
    return {
        "Letters": overlap(set(enumerate(a.mass)), set(enumerate(b.mass))),
        "Size": Fraction(min(a.count, b.count), max(a.count, b.count) or 1),
        "Direct": Fraction(direct, 2),
        "Row": overlap(a.full.keys(), b.full.keys()),
        "Origins": overlap(a.origins.keys(), b.origins.keys()),
        "Neighbors": overlap(a.neighbors.keys(), b.neighbors.keys()),
        "Adjacent": overlap(a.adjacent.keys(), b.adjacent.keys()),
        "Narrow": overlap(a.narrow, b.narrow),
        "Product": Fraction(shared, union or 1),
        "Frame": overlap(a.frames.keys(), b.frames.keys()),
    }


@lru_cache(maxsize=8192)
def ways(n: int, k: int) -> int:
    """Reuse subset sizes across columns, words and comparisons."""
    return comb(n, k)


def coverage[T](
    count: int, observations: Counter[T], k: int
) -> tuple[int, dict[T, int]]:
    """Count the k-use subsets in which each column appears at least once."""
    total = ways(count, k)
    by_frequency = {f: total - ways(count - f, k) for f in set(observations.values())}
    return total, {c: by_frequency[f] for c, f in observations.items()}


def equal_overlap[T](a: Counter[T], n: int, b: Counter[T], m: int, k: int) -> Fraction:
    """Sum intersections and unions over all pairs of k-use subsets, then divide."""
    first, left = coverage(n, a, k)
    second, right = coverage(m, b, k)
    shared = sum(left[c] * right[c] for c in left.keys() & right.keys())
    union = second * sum(left.values()) + first * sum(right.values()) - shared
    return Fraction(shared, union or 1)


def balanced_scores(a: Row, b: Row, k: int) -> dict[str, Fraction]:
    """Use the same number k of observed uses for all three Masses."""
    return {
        "Row-k": equal_overlap(a.full, a.count, b.full, b.count, k),
        "Origins-k": equal_overlap(a.origins, a.count, b.origins, b.count, k),
        "Neighbors-k": equal_overlap(a.neighbors, a.count, b.neighbors, b.count, k),
        "Adjacent-k": equal_overlap(a.adjacent, a.count, b.adjacent, b.count, k),
        "Frame-k": equal_overlap(a.frames, a.count, b.frames, b.count, k),
    }


def decisions(rows: list[Row]) -> Iterator[tuple[str, bool, int]]:
    """Use all eight directed comparisons, with exact ties and whole-line abstention."""
    pairs: dict[tuple[int, int], dict[str, Fraction]] = {}
    for i, j in combinations(range(4), 2):
        pairs[(i, j)] = pairs[(j, i)] = scores(rows[i], rows[j])
    missing = any(not row.count for row in rows)
    # Partner, then associated foil, then remaining foil for each reference.
    for i, (p, q, r) in enumerate([(1, 2, 3), (0, 3, 2), (3, 0, 1), (2, 1, 0)]):
        for foil in (q, r):
            a, b, c = rows[i], rows[p], rows[foil]
            k = min(a.count, b.count, c.count)
            partner = pairs[(i, p)] | balanced_scores(a, b, k)
            other = pairs[(i, foil)] | balanced_scores(a, c, k)
            for method, positive in partner.items():
                negative = other[method]
                outcome = (
                    0 if missing else (positive > negative) - (positive < negative)
                )
                yield method, foil == q, outcome


def inspect(rows: list[Row], mass: str) -> None:
    """Show which immediate columns and frames support a particular comparison."""
    a = next(row for row in rows if row.mass == mass)
    print("Probe", [(r.mass, r.count) for r in rows])
    others = [b for b in rows if b is not a]
    for b in others:
        print(a.mass, b.mass, {k: str(v) for k, v in scores(a, b).items()})
        print("shared narrow columns", sorted(a.narrow & b.narrow))
        print("shared frames", sorted(a.frames.keys() & b.frames.keys()))
    for b, c in combinations(others, 2):
        k = min(a.count, b.count, c.count)
        print("With", k, "uses of each Mass")
        for other in (b, c):
            shares = balanced_scores(a, other, k)
            print(
                a.mass,
                other.mass,
                {name: f"{float(v):.6f}" for name, v in shares.items()},
            )


def summary(outcomes: Counter[int]) -> str:
    """Report wins, losses, ties and half-credit accuracy."""
    if not outcomes:
        return "No probes"
    wins, losses, ties = outcomes[1], outcomes[-1], outcomes[0]
    rate = (wins + ties / 2) / outcomes.total()
    return f"{wins}/{losses}/{ties} {rate:.1%}"


def evaluate(
    corpus: Corpus,
    tests: list[Probe],
    control: Control,
    show: str | None,
    *,
    blocks: bool = False,
) -> None:
    """Aggregate within groups, also isolating the associated foils."""
    groups = ("all", "kind", "near", "linked", "associated", "opposite")
    totals: dict[str, Results] = {g: defaultdict(Counter) for g in groups}
    missing: Counter[str] = Counter()
    included: Counter[str] = Counter()
    for group, words in tests:
        rows = corpus.rows(words, control)
        if not rows:
            continue
        included[group] += 1
        if any(not r.count for r in rows):
            missing[group] += 1
        if show is not None and show in words:
            if control.shared:
                print("Excluded frames", sorted(corpus.common_frames(words)))
            inspect(rows, show)
        votes: defaultdict[tuple[str, str], list[int]] = defaultdict(list)
        for method, related, result in decisions(rows):
            votes[("all", method)].append(result)
            votes[(group, method)].append(result)
            if related and group == "linked":
                votes[("associated", method)].append(result)
        for (name, method), values in votes.items():
            if blocks:
                net = sum(values)
                totals[name][method][(net > 0) - (net < 0)] += 1
            else:
                totals[name][method].update(values)
    if control.shared:
        print("Matched blocks", dict(included))
    print("Missing blocks", dict(missing))
    print("Method", *totals, sep="\t")
    for method in totals["all"]:
        print(method, *(summary(r[method]) for r in totals.values()), sep="\t")


def sentences(sources: list[str], split: str) -> Iterator[str]:
    """Stream sentences from each requested file."""
    for source in sources:
        with (Path("tmp/symbols") / source / f"{split}.txt").open(
            encoding="utf-8"
        ) as f:
            yield from f


def training(sources: list[str]) -> Iterator[str]:
    """Read only the training splits for the four-word comparisons."""
    return sentences(sources, "train")


def main() -> None:
    """Run the frozen four-word comparisons."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="*", default=["brown"])
    parser.add_argument(
        "--replication", action="store_true", help="Use the independent probe list."
    )
    parser.add_argument(
        "--show", type=str.casefold, help="Explain comparisons involving this Mass."
    )
    parser.add_argument(
        "--blocks", action="store_true", help="Count each quartet once by majority."
    )
    ablation = parser.add_mutually_exclusive_group()
    ablation.add_argument(
        "--shuffle", type=int, help="Reorder each sentence with this seed."
    )
    ablation.add_argument("--apart", action="store_true", help="Exclude co-mentions.")
    ablation.add_argument(
        "--equal", type=int, help="Sample equal counts with this seed."
    )
    ablation.add_argument(
        "--rematch", type=int, help="Permute right endpoints with this seed."
    )
    ablation.add_argument(
        "--shared",
        action="store_true",
        help="Require a common frame, then remove its occurrences.",
    )
    args = parser.parse_args()
    tests = probes("replication.txt" if args.replication else "probes.txt")
    wanted = {w for _, words in tests for w in words}
    if args.show is not None and args.show not in wanted:
        parser.error("Choose a word from the probe list for --show.")
    data = Corpus(training(args.sources), wanted, args.shuffle)
    evaluate(
        data,
        tests,
        Control(
            apart=args.apart, equal=args.equal, rematch=args.rematch, shared=args.shared
        ),
        args.show,
        blocks=args.blocks,
    )


if __name__ == "__main__":
    main()
