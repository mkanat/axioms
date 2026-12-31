"""Test whether supplied Meaning links reveal new positions for unseeded words."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise, starmap
from random import Random
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT, number
from ai.training.meaning.run import overlap, probes

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

type Pair = tuple[str, str]
type Columns = dict[str, set[tuple[str, int]]]
type PositionSets = dict[str, int]
type Table = dict[str, list[int]]
type Vote = Callable[[str, str, str], tuple[int, int]]

TRAIN_LIMIT = 100_000_000


def rows(corpus: str, split: str) -> Iterator[tuple[str, list[str]]]:
    """Use complete paragraphs, screening held-out books before asking questions."""
    bad = excluded(split) if corpus == "pg19" and split != "train" else set()
    folder = ROOT / corpus
    total = 0
    with (
        (folder / f"{split}.ids").open(encoding="utf-8") as ids,
        (folder / f"{split}.txt").open(encoding="utf-8") as lines,
    ):
        for doc, line in zip(ids, lines, strict=True):
            if doc.strip() in bad:
                continue
            row = line.casefold().split()
            yield doc.strip(), row
            total += len(row)
            if split == "train" and total >= TRAIN_LIMIT:
                break


class Training:
    """Preserve literal signed positions and each seed's place in its quartet."""

    def __init__(
        self,
        groups: list[list[str]],
        counts: Counter[str],
        text: Iterable[list[str]],
    ) -> None:
        """Use the 512 most frequent alphabetic origins if no quartets are supplied."""
        self.groups = groups
        self.counts = counts
        origins = [w for group in groups for w in group]
        if not groups:
            origins = sorted(
                (w for w in counts if w.isalpha()), key=lambda w: (-counts[w], w)
            )[:512]
        self.width = len(origins) * 2
        masks: Counter[str] = Counter()
        for i, word in enumerate(origins):
            masks[word] |= 1 << (2 * i)
        self.seeds: Columns = {w: set() for w in masks}
        self.literal: PositionSets = {
            w: 0
            for w, n in counts.items()
            if 128 <= n < 8192 and w.isalpha() and w not in masks
        }
        self.after: dict[str, set[str]] = {w: set() for w in self.literal}
        if groups:
            self.after.update({w: set() for w in masks})
        for row in text:
            for p, x in pairwise(row):
                if x in self.literal and p in self.after:
                    self.after[p].add(x)
                if groups and p in masks:
                    self.seeds[p].add((x, -1))
                if groups and x in masks:
                    self.seeds[x].add((p, 1))
                if p in masks and x in self.literal:
                    self.literal[x] |= masks[p]
                if x in masks and p in self.literal:
                    self.literal[p] |= masks[x] << 1

    def match(self, group: list[str], *, positions: bool) -> int:
        """Maximize total pair agreement without using the supplied partner labels."""

        def similarity(a: str, b: str) -> Fraction:
            if positions:
                return overlap(self.seeds[a], self.seeds[b])
            low, high = sorted((self.counts[a], self.counts[b]))
            return Fraction(low, high or 1)

        def quality(code: int) -> tuple[Fraction, list[list[str]]]:
            pairs = sorted(
                sorted((a, group[i ^ code]))
                for i, a in enumerate(group)
                if i < (i ^ code)
            )
            return -sum(starmap(similarity, pairs), Fraction()), pairs

        return min((1, 2, 3), key=quality)

    def choices(self) -> Table:
        """One of three perfect matchings per quartet, preserving every endpoint."""
        if not self.groups:
            return {}
        return {
            "Meaning": [1] * len(self.groups),
            "Cross1": [2] * len(self.groups),
            "Cross2": [3] * len(self.groups),
            "Size": [self.match(g, positions=False) for g in self.groups],
            "Mobility": [self.match(g, positions=True) for g in self.groups],
        }


def permute(bits: int, mapping: list[int]) -> int:
    """Move each occupied column to its partner column, preserving direction."""
    out = 0
    while bits:
        last = bits & -bits
        out |= 1 << mapping[last.bit_length() - 1]
        bits ^= last
    return out


def paired(positions: PositionSets, codes: list[int]) -> PositionSets:
    """Keep each quartet distinct even if a Mass recurs in a different one."""
    mapping = [i ^ (2 * codes[i // 8]) for i in range(8 * len(codes))]
    return {word: permute(bits, mapping) for word, bits in positions.items()}


def widths(train: Training) -> dict[str, tuple[int, int]]:
    """Count signed seed columns on each side, ignoring the actual spellings."""
    plus = sum(1 << i for i in range(0, train.width, 2))
    return {
        w: ((bits & plus).bit_count(), (bits & (plus << 1)).bit_count())
        for w, bits in train.literal.items()
    }


def direct(train: Training, codes: list[int], *, reverse: bool = False) -> Vote:
    """Vote for the candidate actually observed after each partner."""
    partners: dict[str, list[str]] = defaultdict(list)
    for group, code in zip(train.groups, codes, strict=True):
        for i, w in enumerate(group):
            partners[w].append(group[i ^ code])
    offset = 1 if reverse else -1

    def vote(p: str, x: str, y: str) -> tuple[int, int]:
        score = sum(
            ((x, offset) in train.seeds[a]) - ((y, offset) in train.seeds[a])
            for a in partners[p]
        )
        return score, len(partners[p])

    return vote


def sign(n: int) -> int:
    """Positive indicates support for the first alternative."""
    return (n > 0) - (n < 0)


def indirect(train: Training, origins: PositionSets, answers: PositionSets) -> Vote:
    """Each known occupant chooses the new Mass with more similar Mobility."""
    known = {w: (row, row.bit_count()) for w, row in origins.items()}

    def vote(p: str, x: str, y: str) -> tuple[int, int]:
        a, b = answers[x], answers[y]
        na, nb = a.bit_count(), b.bit_count()
        score = 0
        for z in train.after[p]:
            bits, n = known[z]
            # Compare two intersection / union fractions exactly. The common
            # product of the intersections cancels. Empty rows give no vote.
            left = (bits & a).bit_count() * (n + nb)
            right = (bits & b).bit_count() * (n + na)
            score += sign(left - right)
        return score, max(len(train.after[p]), 1)

    return vote


class Case(NamedTuple):
    """Two ordered pairs seen in one document, absent in training either way."""

    doc: str
    p: str
    x: str
    q: str
    y: str


def cases(
    train: Training, text: Iterable[tuple[str, list[str]]], *, seed: int = 0
) -> tuple[list[Case], list[Case]]:
    """Shuffle occurrence indices within each count band before checking pairs."""
    seen: set[Pair] = set()
    groups: dict[tuple[str, bool, int], list[Pair]] = defaultdict(list)
    for doc, row in text:
        for p, x in pairwise(row):
            if (
                p not in train.after
                or x not in train.literal
                or p == x
                or x in train.after[p]
                or (p, x) in seen
            ):
                continue
            seen.add((p, x))
            groups[(doc, p in train.seeds, train.counts[x].bit_length())].append((p, x))

    first: list[Case] = []
    second: list[Case] = []
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    for (doc, seeded, _), pairs in groups.items():
        order = list(range(len(pairs)))
        rng.shuffle(order)
        # Discard invalid draws as a whole. No spelling or eligibility test
        # chooses the next partner, changes the random stream or reuses a pair.
        for i in range(1, len(order), 2):
            p, x = pairs[order[i - 1]]
            q, y = pairs[order[i]]
            if (
                len({p, q, x, y}) == 4
                and y not in train.after[p]
                and x not in train.after[q]
            ):
                (first if seeded else second).append(Case(doc, p, x, q, y))
    print(len(seen), "new adjacent pairs")
    return first, second


def hash_checks(cases: list[Case]) -> tuple[int, int]:
    """Score two spelling-only shortcuts on a ±1 scale, outside the voters."""
    ordered = unordered = 0
    for _, p, x, q, y in cases:
        original = number(f"{p} {x}") - number(f"{q} {y}")
        swapped = number(f"{p} {y}") - number(f"{q} {x}")
        ordered += sign(original - swapped)
        unordered += sign(abs(original) - abs(swapped))
    return ordered, unordered


def score(cases: list[Case], vote: Vote) -> list[int]:
    """Hide answer order from the voter. Ties score zero on a ±1 scale."""
    results: list[int] = []
    for _, p, a, q, b in cases:
        x, y = sorted((a, b))
        v, m = vote(p, x, y)
        w, n = vote(q, x, y)
        results.append((1 if a == x else -1) * sign(v * n - w * m))
    return results


def evaluate(train: Training, cases: list[Case], *, seeded: bool) -> Table:
    """Compare identical assignments under each realignment of seed positions."""
    results: Table = {}
    literal = train.literal
    if not seeded:
        width = train.width
        mirror = [i ^ 1 for i in range(width)]
        flipped = {w: permute(row, mirror) for w, row in literal.items()}
        shift = [(i + 2 * (width // 4)) % width for i in range(width)]
        shifted = {w: permute(row, shift) for w, row in literal.items()}
        # Indexed by sign and rank only. Overlap on each side now equals the
        # smaller row width on that side, irrespective of which words occurred.
        counts = {
            w: ((1 << a) - 1) | (((1 << b) - 1) << (width // 2))
            for w, (a, b) in widths(train).items()
        }
        results["Mass"] = score(cases, indirect(train, literal, literal))
        results["Mirror"] = score(cases, indirect(train, literal, flipped))
        results["Shift"] = score(cases, indirect(train, literal, shifted))
        results["Widths"] = score(cases, indirect(train, counts, counts))
        if not train.groups:
            # Leave the 512-origin eligibility rules in place. Only the
            # signed columns available for comparison change.
            for k in (1, 8, 64):
                if 2 * k >= width:
                    continue
                first = (1 << (2 * k)) - 1
                last = first << (width - 2 * k)
                for name, mask in (("First", first), ("Last", last)):
                    subset = {w: bits & mask for w, bits in literal.items()}
                    results[f"{name} {k}"] = score(
                        cases, indirect(train, subset, subset)
                    )
    for name, codes in train.choices().items():
        if seeded:
            results[name] = score(cases, direct(train, codes))
            if name == "Meaning":
                results["Mirror"] = score(cases, direct(train, codes, reverse=True))
            print(name, "shares", codes.count(1), "intended quartets")
        else:
            moved = paired(literal, codes)
            either = {w: row | moved[w] for w, row in literal.items()}
            results[name + " only"] = score(cases, indirect(train, literal, moved))
            results[name] = score(cases, indirect(train, either, either))
    return results


def report(cases: list[Case], results: Table, *, trace: bool) -> None:
    """Summarize per-document differences on the same matched questions."""
    totals = Counter(h.doc for h in cases)
    print(len(cases), "assignments", len(totals), "documents")
    if not cases:
        return
    doc, n = totals.most_common(1)[0]
    print("Largest contributor", doc, n)
    ordered, unordered = hash_checks(cases)
    print(
        "Hash gaps, ordered and absolute",
        f"{(1 + ordered / len(cases)) / 2:.2%}",
        f"{(1 + unordered / len(cases)) / 2:.2%}",
    )
    for rule, outcomes in results.items():
        equal = sum(v / totals[h.doc] for h, v in zip(cases, outcomes, strict=True))
        print(
            rule,
            *(outcomes.count(k) for k in (1, -1, 0)),
            f"{(1 + sum(outcomes) / len(cases)) / 2:.2%}",
            "equal documents",
            f"{(1 + equal / len(totals)) / 2:.2%}",
        )
    contrasts = ["Cross", "Mobility"] if "Meaning" in results else []
    if "Mass" in results and "Meaning" in results:
        contrasts.append("Mass")
        changes = Counter(zip(results["Mass"], results["Meaning"], strict=True))
        print("Mass to Meaning", "rescued", changes[(-1, 1)], "lost", changes[(1, -1)])
    for other in contrasts:
        margins: Counter[str] = Counter()
        for i, case in enumerate(cases):
            alt = (
                results["Cross1"][i] + results["Cross2"][i]
                if other == "Cross"
                else 2 * results[other][i]
            )
            margins[case.doc] += 2 * results["Meaning"][i] - alt
        signs = Counter(sign(v) for v in margins.values())
        print("Meaning vs", other, "documents", *(signs[k] for k in (1, -1, 0)))
        if len(totals) > 1:
            gap = margins.total()
            rest = [
                (gap - margins[doc]) / (4 * (len(cases) - n))
                for doc, n in totals.items()
            ]
            print(
                "difference",
                f"{gap / (4 * len(cases)):+.2%}",
                "drop one",
                f"{min(rest):+.2%}",
                f"{max(rest):+.2%}",
            )
    if trace:
        print(*Case._fields, *results, sep="\t")
        for i, case in enumerate(cases):
            print(*case, *(v[i] for v in results.values()), sep="\t")


def matched[T](cases: list[Case], results: Table, labels: dict[str, T]) -> None:
    """Keep previously scored draws with identical labels for their answers."""
    subset = [i for i, h in enumerate(cases) if labels[h.x] == labels[h.y]]
    report(
        [cases[i] for i in subset],
        {rule: [v[i] for i in subset] for rule, v in results.items()},
        trace=False,
    )


def load(corpus: str, *, replication: bool = False, frequent: bool = False) -> Training:
    """Build all position sets before reading any held-out text."""
    groups = (
        []
        if frequent
        else [g for _, g in probes("replication.txt" if replication else "probes.txt")]
    )
    counts: Counter[str] = Counter()
    for _, row in rows(corpus, "train"):
        counts.update(row)
    train = Training(groups, counts, (row for _, row in rows(corpus, "train")))
    print(
        counts.total(),
        "training tokens",
        len(train.seeds),
        "origins",
        len(train.literal),
        "unseeded Masses",
        flush=True,
    )
    return train


def main() -> None:
    """Read all training observations before constructing held-out trials."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki"])
    parser.add_argument("split", choices=["dev", "test"])
    origins = parser.add_mutually_exclusive_group()
    origins.add_argument("--replication", action="store_true")
    origins.add_argument("--frequent", action="store_true")
    parser.add_argument("--pair-seed", type=int, default=0)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    train = load(args.corpus, replication=args.replication, frequent=args.frequent)
    if args.frequent:
        print("First eight", *list(train.seeds)[:8])
    print("Shuffle seed", args.pair_seed)
    first, second = cases(train, rows(args.corpus, args.split), seed=args.pair_seed)
    if train.groups:
        print("Supplied origin")
        report(first, evaluate(train, first, seeded=True), trace=args.trace)
    print("Unseeded origin", flush=True)
    results = evaluate(train, second, seeded=False)
    report(second, results, trace=args.trace)
    print("Matched signed widths")
    bands = {w: (a.bit_length(), b.bit_length()) for w, (a, b) in widths(train).items()}
    matched(second, results, bands)
    if args.frequent:
        print("Identical signed positions at the first eight origins")
        mask = (1 << 16) - 1
        matched(second, results, {w: bits & mask for w, bits in train.literal.items()})


if __name__ == "__main__":
    main()
