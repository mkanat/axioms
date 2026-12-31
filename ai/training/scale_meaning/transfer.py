"""Borrow positions from third Masses to assign two novel holes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.meaning.run import overlap, probes, summary
from ai.training.scale_meaning.run import (
    SOURCE,
    align,
    collect,
    compare,
    corpus,
    narrow,
    strict_pairing,
)
from ai.training.scale_meaning.sampling import checks, proposals

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.scale_meaning.run import Frame, Inventory, Pairs, Scores, Window
    from ai.training.scale_meaning.sampling import Design


@dataclass(frozen=True)
class Hole:
    """A held-out occurrence with exactly two visible origins."""

    doc: str
    frame: Frame
    answer: str


def queries(split: str, vocabulary: set[str]) -> list[Hole]:
    """Retain one example of each distinct three-Mass interval."""
    holes: list[Hole] = []
    seen: set[tuple[Frame, str]] = set()
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as lines,
        (SOURCE / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for doc, line in zip(ids, lines, strict=True):
            tokens = line.casefold().split()
            for i in range(1, len(tokens) - 1):
                answer = tokens[i]
                if answer not in vocabulary:
                    continue
                frame = tokens[i - 1], tokens[i + 1]
                if (frame, answer) not in seen:
                    seen.add((frame, answer))
                    holes.append(Hole(doc.strip(), frame, answer))
    return holes


class Positions:
    """Observed placements restricted to the fixed vocabulary."""

    def __init__(self, data: dict[str, list[Window]], frames: set[Frame]):
        """Keep the counts of both columns and the joint occupants."""
        self.sizes = {word: len(rows) for word, rows in data.items()}
        self.left: dict[str, Counter[str]] = {}
        self.right: dict[str, Counter[str]] = {}
        self.occupants: dict[Frame, set[str]] = {frame: set() for frame in frames}
        self.articles: dict[str, set[int]] = {}
        self.columns: dict[str, dict[str, Inventory]] = {}
        for word, windows in data.items():
            self.left[word] = Counter(r[2] for r in windows)
            self.right[word] = Counter(r[3] for r in windows)
            self.articles[word] = {r[0] for r in windows}
            rows = align(windows)
            self.columns[word] = {k: rows[k] for k in ("Single", "Both", "Mirror")}
            for _, _, left, right, _ in windows:
                if (left, right) in frames:
                    self.occupants[(left, right)].add(word)

    def count(self, word: str, frame: Frame) -> int:
        """Count pairs of witnesses for two independently observed positions."""
        left, right = frame
        return self.left[word][left] * self.right[word][right]

    def match(
        self,
        holes: list[Hole],
        *,
        sparse: bool,
        seed: int = 0,
        design: Design = "priority",
    ) -> tuple[int, list[tuple[Hole, Hole]]]:
        """Require the same observed positions in all four possible placements."""

        def requirement(word: str, frame: Frame) -> tuple[str, ...] | None:
            if word in frame or word in self.occupants[frame]:
                return None
            if not sparse:
                return ("both",) if self.count(word, frame) else None
            # Only one origin has been observed. It must be identical in the two
            # holes, so even the counts at this origin cannot break the tie.
            left, right = frame
            before, after = self.left[word][left], self.right[word][right]
            if not self.occupants[frame] or bool(before) == bool(after):
                return None
            return ("-", left) if before else ("+", right)

        available: list[Hole] = []
        targets: list[tuple[str, ...]] = []
        for hole in holes:
            if target := requirement(hole.answer, hole.frame):
                available.append(hole)
                targets.append(target)
        used: set[int] = set()
        pairs: list[tuple[Hole, Hole]] = []
        for i, j in proposals(available, targets, design=design, seed=seed):
            if i in used or j in used or targets[i] != targets[j]:
                continue
            one, two = available[i], available[j]
            if (
                one.doc != two.doc
                and one.answer != two.answer
                and one.frame != two.frame
                and requirement(one.answer, two.frame) == targets[i]
                and requirement(two.answer, one.frame) == targets[i]
            ):
                pairs.append((one, two))
                if design != "all":
                    used.update((i, j))
        return len(available), pairs


def sign(n: int | Fraction) -> int:
    """Preserve ties in a comparison."""
    return (n > 0) - (n < 0)


def columns(pos: Positions, f: Frame, g: Frame, x: str, y: str) -> int:
    """Count pairs of independent witnesses for the two possible assignments."""
    return sign(pos.count(x, f) * pos.count(y, g) - pos.count(x, g) * pos.count(y, f))


def pairing(
    scores: Callable[[str, str], Scores], p: str, q: str, x: str, y: str
) -> Pairs:
    """Index all six comparisons, with p, q occupying the two training holes."""
    words = p, q, x, y
    pairs: Pairs = {}
    for i, j in combinations(range(4), 2):
        pairs[(i, j)] = pairs[(j, i)] = scores(words[i], words[j])
    return pairs


def predictor(
    pos: Positions, small: set[Frame]
) -> Callable[[Frame, Frame, str, str], dict[str, int]]:
    """Reuse observed comparisons without giving the decision rule an answer."""

    @cache
    def scores(a: str, b: str) -> Scores:
        if a > b:
            return scores(b, a)
        answer = compare(pos.columns[a], pos.columns[b], small, pooled=False)
        answer["Article"] = overlap(pos.articles[a], pos.articles[b])
        low, high = sorted((pos.sizes[a], pos.sizes[b]))
        answer["Size"] = Fraction(low, high or 1)
        return answer

    def predict(f: Frame, g: Frame, x: str, y: str) -> dict[str, int]:
        # Positive favors x in f and y in g. A swap negates every decision.
        direct = columns(pos, f, g, x, y)
        methods = ("Single", "Both", "Narrow", "Article", "Mirror", "Size")
        votes = {
            f"{name} {role}": 0
            for name in methods
            for role in ("occupants", "candidates", "strict")
        }
        for p, q in product(pos.occupants[f], pos.occupants[g]):
            pairs = pairing(scores, p, q, x, y)
            px, py, qx, qy = scores(p, x), scores(p, y), scores(q, x), scores(q, y)
            for name in methods:
                votes[f"{name} occupants"] += sign(px[name] - py[name]) - sign(
                    qx[name] - qy[name]
                )
                votes[f"{name} candidates"] += sign(px[name] - qx[name]) - sign(
                    py[name] - qy[name]
                )
                # Pairing 2 links p to x and q to y. Pairing 3 exchanges them.
                choice = strict_pairing(pairs, name)
                votes[f"{name} strict"] += (choice == 2) - (choice == 3)
        return {"Columns": direct, **{k: sign(v) for k, v in votes.items()}}

    return predict


def evaluate(
    pos: Positions, pairs: list[tuple[Hole, Hole]], small: set[Frame], *, trace: bool
) -> None:
    """Compare predictions on the same holes and sorted alternatives."""
    predict = predictor(pos, small)
    results: dict[str, Counter[int]] = defaultdict(Counter)
    by_article: dict[str, Counter[int]] = defaultdict(Counter)
    supported = 0
    for one, two in pairs:
        x, y = sorted((one.answer, two.answer))
        gold = 1 if x == one.answer else -1
        f, g = one.frame, two.frame
        decisions = predict(f, g, x, y)
        supported += int(bool(pos.occupants[f] and pos.occupants[g]))
        if trace:
            print(
                one,
                two,
                sorted(pos.occupants[f]),
                sorted(pos.occupants[g]),
                gold * decisions["Columns"],
                gold * decisions["Both occupants"],
                gold * decisions["Both candidates"],
                gold * decisions["Narrow candidates"],
            )
        for doc in (one.doc, two.doc):
            by_article[doc][gold * decisions["Narrow candidates"]] += 1
        for name, decision in decisions.items():
            results[name][gold * decision] += 1
            if name != "Columns":
                results[f"{name}+Columns"][
                    gold * (decision or decisions["Columns"])
                ] += 1

    print(len(pairs), "disjoint pairs", supported, "with witnesses in both holes")
    for name, counts in results.items():
        print(name, summary(counts))
    # Repeated words from one article may account for many pairs.
    complete = results["Narrow candidates"]
    retained = [complete - group for group in by_article.values() if group != complete]
    if retained:
        rates = [(c[1] + c[0] / 2) / c.total() for c in retained]
        print(
            f"Narrow candidates after dropping each of {len(retained)} articles: {min(rates):.1%} to {max(rates):.1%}"
        )


def audit(
    pos: Positions, holes: list[Hole], small: set[Frame], *, sparse: bool
) -> None:
    """Test the former shortcut and a design that discards rejected pairs."""
    _, legacy = pos.match(holes, sparse=sparse, design="legacy")
    print("Former selection", len(legacy))
    checks(legacy)
    predict = predictor(pos, small)
    previous: Counter[int] = Counter()
    for a, b in legacy:
        x, y = sorted((a.answer, b.answer))
        gold = 1 if x == a.answer else -1
        choice = (
            predict(a.frame, b.frame, x, y)["Narrow candidates"]
            if sparse
            else columns(pos, a.frame, b.frame, x, y)
        )
        previous[gold * choice] += 1
    print("Historical", "Narrow candidates" if sparse else "Columns", summary(previous))
    methods = ("Columns", "Single candidates", "Both candidates", "Narrow candidates")
    print("Without rematching", *methods, sep="\t")
    for seed in range(1, 9):
        _, pairs = pos.match(holes, sparse=sparse, design="once", seed=seed)
        results: dict[str, Counter[int]] = defaultdict(Counter)
        for one, two in pairs:
            x, y = sorted((one.answer, two.answer))
            gold = 1 if x == one.answer else -1
            decisions = predict(one.frame, two.frame, x, y)
            for method in methods:
                results[method][gold * decisions[method]] += 1
        print(seed, len(pairs), *(summary(results[m]) for m in methods), sep="\t")


def exhaustive(
    pos: Positions, holes: list[Hole], small: set[Frame], *, sparse: bool
) -> None:
    """Compare every legal pair, giving equal weight to pairs or to triples."""
    eligible, pairs = pos.match(holes, sparse=sparse, design="all")
    predict = predictor(pos, small)
    results: dict[str, Counter[int]] = defaultdict(Counter)
    per_hole: dict[Hole, Counter[str]] = defaultdict(Counter)
    degree: Counter[Hole] = Counter()
    for a, b in pairs:
        x, y = sorted((a.answer, b.answer))
        gold = 1 if x == a.answer else -1
        if sparse:
            decisions = predict(a.frame, b.frame, x, y)
        else:
            decisions = {"Columns": columns(pos, a.frame, b.frame, x, y)}
        degree.update((a, b))
        for method, choice in decisions.items():
            results[method][gold * choice] += 1
            per_hole[a][method] += gold * choice
            per_hole[b][method] += gold * choice
    print(len(pairs), "all pairs", len(degree), "participating triples of", eligible)
    checks(pairs)
    for method, outcomes in results.items():
        net = sum(Fraction(votes[method], degree[h]) for h, votes in per_hole.items())
        average = (1 + net / len(degree)) / 2
        print(method, summary(outcomes), "by triple", f"{float(average):.1%}")


def sampled_vocabulary() -> set[str]:
    """Repeat with a label-free sample of training Masses at usable frequencies."""
    counts: Counter[str] = Counter()
    for _, tokens in corpus():
        counts.update(tokens)
    eligible = [
        word for word, n in counts.items() if word.isalpha() and 1024 <= n <= 16384
    ]
    return set(sorted(eligible, key=number)[:1024])


def main() -> None:
    """Evaluate once on development or test paragraphs from unseen articles."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--pair-seed", type=int, default=0)
    parser.add_argument(
        "--all-pairs",
        action="store_true",
        help="Score all compatible pairs in place of disjoint samples.",
    )
    parser.add_argument(
        "--audit",
        action="store_true",
        help="Check old keys and independent pair draws.",
    )
    parser.add_argument(
        "--from-counts",
        action="store_true",
        help="Draw the inventory directly from training instead of using probe words.",
    )
    args = parser.parse_args()
    if args.all_pairs and (args.audit or args.trace or args.pair_seed):
        parser.error("--all-pairs is separate from the disjoint sample options")
    vocabulary = (
        sampled_vocabulary()
        if args.from_counts
        else {w for _, words in probes() for w in words}
    )
    holes = queries(args.split, vocabulary)
    data, _ = collect(vocabulary)
    print(
        "Vocabulary",
        len(vocabulary),
        "occurrences",
        sum(map(len, data.values())),
        flush=True,
    )
    small = narrow(data)
    pos = Positions(data, {h.frame for h in holes})
    del data
    for sparse in (False, True):
        print("One common origin" if sparse else "Both separate origins")
        if args.all_pairs:
            exhaustive(pos, holes, small, sparse=sparse)
            continue
        eligible, pairs = pos.match(holes, sparse=sparse, seed=args.pair_seed)
        print("Unique holes", len(holes), "individually novel", eligible)
        print("Pair seed", args.pair_seed)
        checks(pairs)
        evaluate(pos, pairs, small, trace=args.trace)
        if args.audit:
            audit(pos, holes, small, sparse=sparse)


if __name__ == "__main__":
    main()
