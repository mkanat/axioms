"""Test whether one word can suggest new observed positions for another."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from sys import intern
from typing import TYPE_CHECKING

from .run import Control, Corpus, balanced_scores, probes, scores, sentences

if TYPE_CHECKING:
    from .run import Row

type Choices = dict[str, list[int]]
type Frame = tuple[str, str]


def select(target: Row, sources: list[Row]) -> Choices:
    """Pick a source without looking at the evaluation label or held-out sentences."""
    k = min(target.count, *(row.count for row in sources))
    evidence: list[dict[str, Fraction]] = []
    for source in sources:
        measures = scores(target, source) | balanced_scores(target, source, k)
        measures["Frequent"] = Fraction(source.count)
        measures["Rare"] = Fraction(-source.count)
        evidence.append(measures)
    selected = {"Any": list(range(len(sources)))}
    for method in evidence[0]:
        best = max(row[method] for row in evidence)
        selected[method] = [i for i, row in enumerate(evidence) if row[method] == best]
    return selected


def ranked(candidates: Counter[Frame], target: Row) -> dict[str, set[Frame]]:
    """Return all frames tied for first place using training observations only."""
    counts = max(candidates.values())
    supported = {
        (left, right): (
            int((left, 1) in target.adjacent) + int((right, -1) in target.adjacent),
            n,
        )
        for (left, right), n in candidates.items()
    }
    best = max(supported.values())
    return {
        "Any": set(candidates),
        "Count": {f for f, n in candidates.items() if n == counts},
        "Sides then count": {f for f, key in supported.items() if key == best},
    }


def combinations_by_count(
    adjacent: Counter[tuple[str, int]],
    occupied: Counter[Frame],
    allowed: set[Frame] | None = None,
) -> set[Frame]:
    """Maximize the less witnessed of two sides, then the more witnessed."""
    left = {w: n for (w, d), n in adjacent.items() if d == 1}
    right = {w: n for (w, d), n in adjacent.items() if d == -1}
    best = (0, 0)
    winners: set[Frame] = set()

    def consider(pair: Frame, key: tuple[int, int]) -> None:
        nonlocal best
        if pair in occupied or (allowed is not None and pair not in allowed):
            return
        if key > best:
            best = key
            winners.clear()
        if key == best:
            winners.add(pair)

    if allowed is not None and len(allowed) < len(left) * len(right):
        for a, b in allowed:
            if a in left and b in right:
                consider((a, b), (min(left[a], right[b]), max(left[a], right[b])))
        return winners

    # When the Cartesian product is large, both loop bounds only decrease.
    ordered_right = sorted(right, key=right.__getitem__, reverse=True)
    for a in sorted(left, key=left.__getitem__, reverse=True):
        if left[a] < best[0]:
            break
        for b in ordered_right:
            key = min(left[a], right[b]), max(left[a], right[b])
            if key < best:
                break
            consider((a, b), key)
    return winners


def recombine(target: Row, allowed: set[Frame] | None = None) -> set[Frame]:
    """Recombine two independently observed positions around this target."""
    return combinations_by_count(target.adjacent, target.frames, allowed)


@dataclass
class Tally:
    """Count confirmations of one kind of position at matched proposal counts."""

    active: int = 0
    budget: int = 0
    novel: int = 0
    reachable: int = 0
    hits: defaultdict[str, Fraction] = field(
        default_factory=lambda: defaultdict(Fraction)
    )

    first: defaultdict[tuple[str, str], Fraction] = field(
        default_factory=lambda: defaultdict(Fraction)
    )

    combined: Fraction = Fraction()
    restricted: Fraction = Fraction()
    combined_on_matched: Fraction = Fraction()
    witnessed: Fraction = Fraction()
    matched: int = 0

    def compare(
        self,
        target: Row,
        proposals: list[set[Frame]],
        unseen: set[Frame],
        witnessed: set[Frame],
    ) -> None:
        """Measure the effect of requiring a source witness for a recombination."""
        if not all(proposals):
            return
        any_pair = recombine(target)
        limited = recombine(target, set.union(*proposals))
        base = Fraction(len(any_pair & unseen), len(any_pair) or 1)
        self.combined += base
        if limited:
            self.matched += 1
            general = recombine(target, witnessed)
            self.witnessed += Fraction(len(general & unseen), len(general))
            self.combined_on_matched += base
            self.restricted += Fraction(len(limited & unseen), len(limited))

    def add[T](self, choices: Choices, proposals: list[set[T]], unseen: set[T]) -> None:
        """Average over all equally sized proposals and tied source choices."""
        self.novel += len(unseen)
        self.reachable += len(unseen.intersection(set.union(*proposals)))
        b = min(map(len, proposals))
        if not b:
            return
        self.active += 1
        self.budget += b
        confirms = [Fraction(b * len(p & unseen), len(p)) for p in proposals]
        for method, indices in choices.items():
            self.hits[method] += sum((confirms[i] for i in indices), Fraction()) / len(
                indices
            )

    def add_frames(
        self,
        choices: Choices,
        proposals: list[set[Frame]],
        unseen: set[Frame],
        sources: list[Row],
        target: Row,
    ) -> None:
        """Also compare just one proposal per target under three ordering rules."""
        self.add(choices, proposals, unseen)
        if not all(proposals):
            return
        offers = [
            Counter({f: s.frames[f] for f in p})
            for s, p in zip(sources, proposals, strict=True)
        ]
        pooled: Counter[Frame] = Counter()
        for offer in offers:
            pooled.update(offer)
        top = [ranked(c, target) for c in [*offers, pooled]]
        for rule in top[0]:
            credit = [
                Fraction(len(best[rule] & unseen), len(best[rule])) for best in top
            ]
            for method, indices in (choices | {"Pooled": [len(offers)]}).items():
                self.first[(method, rule)] += sum(
                    (credit[i] for i in indices), Fraction()
                ) / len(indices)


def frames(row: Row, target: Row) -> set[Frame]:
    """Select frames requiring at least one new signed position for the target."""
    return {
        (left, right)
        for left, right in row.frames
        if (left, 1) not in target.adjacent or (right, -1) not in target.adjacent
    }


def transfer(
    rows: list[Row],
    held: list[Row],
    totals: dict[str, Tally],
    witnessed: set[Frame],
    show: str | None = None,
) -> None:
    """Use each Mass once as target. The known partner is a diagnostic only."""
    for i, (target, observed) in enumerate(zip(rows, held, strict=True)):
        sources = [s for s in rows if s is not target]
        choices = select(target, sources)
        # Probe pairs occupy rows (0, 1) and (2, 3).
        partner = rows[i ^ 1]
        choices["Intended"] = [sources.index(partner)]
        totals["Adjacent"].add(
            choices,
            [s.adjacent.keys() - target.adjacent.keys() for s in sources],
            observed.adjacent.keys() - target.adjacent.keys(),
        )
        pool = [s.frames.keys() - target.frames.keys() for s in sources]
        novel = observed.frames.keys() - target.frames.keys()
        totals["Frame"].add_frames(choices, pool, novel, sources, target)
        totals["Frame"].compare(target, pool, novel, witnessed)
        proposed = [frames(s, target) for s in sources]
        confirmed = frames(observed, target)
        totals["New neighbor"].add_frames(choices, proposed, confirmed, sources, target)
        if target.mass == show:
            print("Target", target.mass, "and intended partner", partner.mass)
            for j, source in enumerate(sources):
                methods = [
                    method for method, winners in choices.items() if j in winners
                ]
                print("Source", source.mass, "selected by", *methods)
                print(
                    "Frames requiring a new neighbor",
                    len(proposed[j]),
                    "confirmed",
                    sorted(proposed[j] & confirmed),
                )


def observed_frames(sources: list[str]) -> set[Frame]:
    """Record the frames occupied by any training symbol, including punctuation."""
    observed: set[Frame] = set()
    for line in sentences(sources, "train"):
        words = [intern(w) for w in line.casefold().split()]
        observed.update(zip(words[:-2], words[2:], strict=True))
    return observed


def main() -> None:
    """Measure new Mobility suggested by alternative source words."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--replication", action="store_true")
    parser.add_argument(
        "--show",
        type=str.casefold,
        help="Inspect sources and newly witnessed frames for this target.",
    )
    parser.add_argument("--group", choices=["kind", "near", "linked", "opposite"])
    args = parser.parse_args()
    tests = probes("replication.txt" if args.replication else "probes.txt")
    if args.group:
        tests = [pair for pair in tests if pair[0] == args.group]
    wanted = {w for _, words in tests for w in words}
    if args.show is not None and args.show not in wanted:
        parser.error("Choose a target from the selected probes for --show.")
    sources = ["brown", "books"]
    train = Corpus(sentences(sources, "train"), wanted)
    witnessed = observed_frames(sources)
    held = Corpus(sentences(sources, args.split), wanted)
    totals = {name: Tally() for name in ("Adjacent", "Frame", "New neighbor")}
    targets = 0
    for _, words in tests:
        rows = train.rows(words, Control())
        if any(not r.count for r in rows):
            continue
        transfer(rows, held.rows(words, Control()), totals, witnessed, args.show)
        targets += 4
    print("Held-out", args.split, targets, "of", 4 * len(tests), "targets")
    print("Positions\tActive\tBudget\tNovel\tReachable")
    for name, t in totals.items():
        print(name, t.active, t.budget, t.novel, t.reachable, sep="\t")
    print("Expected confirmations", *totals, sep="\t")
    for method in totals["Adjacent"].hits:
        print(
            method, *(f"{float(t.hits[method]):.2f}" for t in totals.values()), sep="\t"
        )

    for name in ("Frame", "New neighbor"):
        t = totals[name]
        rules = ("Any", "Count", "Sides then count")
        print("One proposal per target", name, t.active)
        print("Source", *rules, sep="\t")
        for method in [*t.hits, "Pooled"]:
            print(
                method, *(f"{float(t.first[(method, r)]):.2f}" for r in rules), sep="\t"
            )

    joint = totals["Frame"]
    print("Recombined", f"{float(joint.combined):.2f}", "of", joint.active)
    print("With a source witness", joint.matched, "targets")
    print(
        "Recombined",
        f"{float(joint.combined_on_matched):.2f}",
        "any symbol",
        f"{float(joint.witnessed):.2f}",
        "restricted",
        f"{float(joint.restricted):.2f}",
    )


if __name__ == "__main__":
    main()
