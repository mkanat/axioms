"""Predict the effect of removing three or four words from one- and two-word deletions."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.inference.experiments.behavior.failed.sequences.forcing import (
    comparison,
    forced,
)
from ai.inference.experiments.behavior.failed.sequences.order import triples
from ai.inference.experiments.behavior.failed.sequences.texts import (
    TRIALS,
    sentences,
)
from ai.inference.experiments.compression.tokens.basis import neighbors, reduce_facts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.experiments.behavior.failed.sequences.order import Span


def mask(span: Span) -> int:
    """Represent deletion of a span by its word positions."""
    return ((1 << span.size()) - 1) << span.start


def sign(x: int) -> int:
    """Distinguish ties from either strict choice."""
    return (x > 0) - (x < 0)


def interaction(scores: dict[int, int], a: int, b: int) -> int:
    """Measure how much more it costs to remove a when b is present."""
    if a & b or not a or not b:
        raise ValueError("Expected nonempty disjoint deletions")
    return scores[0] - scores[a] - scores[b] + scores[a | b]


class Prediction(NamedTuple):
    """All predictions are based only on small deletions or positions."""

    x: Span
    y: Span
    z: Span
    rule: str
    answer: int | None
    ordered: int | None
    nearer: int
    summed: int
    ranked: int
    first: int
    last: int
    adjusted: int
    prior: int
    magnitude: int


def predict(n: int, small: dict[int, int], size: int) -> Iterator[Prediction]:
    """Do not provide any likelihoods from three- or four-word deletions here."""
    if any(m.bit_count() > 2 for m in small):
        raise ValueError("Unexpected evidence about the target")
    gain = {
        (i, j): interaction(small, 1 << i, 1 << j) for i, j in combinations(range(n), 2)
    }
    distances = [-v for v in gain.values()]
    basis = reduce_facts(n, neighbors(n, distances))
    # Rank each alternative among one anchor's neighbors, using midranks for ties.
    gain.update({(j, i): v for (i, j), v in gain.items()})
    ranked = {
        (i, j): sum(sign(v - gain[(i, k)]) for k in range(n) if k != i)
        for (i, j), v in gain.items()
    }
    for x, y, z in triples(n, size):
        a, b, c = (s.members() for s in (x, y, z))
        form = comparison(n, a, b, c)
        answer = forced(basis, form)
        ordered = form.from_order(distances)
        if answer is not None and answer != ordered:
            raise AssertionError("Giving the complete order lost a conclusion")
        rule = "open" if answer is None else "chains"
        m1, m2 = [
            sum(gain[(i, j)] for j in b) - sum(gain[(i, j)] for j in c) for i in a
        ]
        rank_gap = sum(ranked[(i, j)] for i in a for j in b) - sum(
            ranked[(i, j)] for i in a for j in c
        )
        if size == 1 and m1 * m2 >= 0:
            if sign(m1 + m2) != answer:
                raise AssertionError("Agreement failed in the drawing")
            rule = "agreement"
        midpoint = form.value(distances)
        if ordered is not None and ordered != sign(midpoint):
            raise AssertionError("The chosen drawing violates a conclusion")
        yield Prediction(
            x,
            y,
            z,
            rule,
            answer,
            ordered,
            # start + stop is twice the center of a span.
            sign(abs(sum(x) - sum(z)) - abs(sum(x) - sum(y))),
            sign(m1 + m2),
            sign(rank_gap),
            sign(m1),
            sign(m2),
            sign(midpoint),
            sign(small[mask(z)] - small[mask(y)]),
            abs(m1 + m2),
        )


def check(p: Prediction, scores: dict[int, int]) -> int:
    """Use both previously withheld measurements in the actual answer."""
    x, y, z = map(mask, (p.x, p.y, p.z))
    return sign(interaction(scores, x, y) - interaction(scores, x, z))


def trial(text: str, scores: dict[int, int]) -> Counter[tuple[int, str, str]]:
    """Keep coverage and accuracy separate and use matched controls."""
    small = {m: v for m, v in scores.items() if m.bit_count() <= 2}
    counts = Counter[tuple[int, str, str]]()
    for size in (1, 2):
        guesses = list(predict(len(text.split()), small, size))
        covered = sum(p.answer is not None for p in guesses)
        by_margin = sorted(guesses, key=lambda p: -p.magnitude)[:covered]
        counts[(size, "margin", "n")] = covered
        counts[(size, "margin", "correct")] = sum(
            check(p, scores) == p.summed for p in by_margin
        )
        for p in guesses:
            actual = check(p, scores)
            counts[(size, p.rule, "n")] += 1
            counts[(size, p.rule, "correct")] += actual == p.answer
            counts[(size, p.rule, "closer")] += actual == p.nearer
            counts[(size, p.rule, "equidistant")] += p.nearer == 0
            counts[(size, p.rule, "first")] += actual == p.first
            counts[(size, p.rule, "last")] += actual == p.last
            counts[(size, p.rule, "summed")] += actual == p.summed
            counts[(size, p.rule, "ranked")] += actual == p.ranked
            counts[(size, p.rule, "adjusted")] += actual == p.adjusted
            counts[(size, p.rule, "prior")] += actual == p.prior
            counts[(size, p.rule, "equal rank")] += p.ranked == 0
            if p.answer is not None:
                counts[(size, p.rule, "rule only")] += (
                    p.answer == actual and p.summed != actual
                )
                counts[(size, p.rule, "sum only")] += (
                    p.answer != actual and p.summed == actual
                )
            counts[(size, p.rule, "tied")] += actual == 0
            if p.answer is None and p.ordered is not None:
                counts[(size, p.rule, "extra by order")] += 1
                counts[(size, p.rule, "extra correct")] += p.ordered == actual
                counts[(size, p.rule, "sum on extra")] += p.summed == actual
    return counts


def exact(row: dict[str, float]) -> dict[int, int]:
    """Use integer arithmetic from the recorded log probabilities onward."""
    scale = max(v.as_integer_ratio()[1] for v in row.values())
    return {
        int(k): v.as_integer_ratio()[0] * (scale // v.as_integer_ratio()[1])
        for k, v in row.items()
    }


def compare_runs(paths: list[Path], other: Path, corpus: tuple[str, ...]) -> None:
    """Check the observations and prediction decisions from two independent runs."""
    changes = Counter[str]()
    for path in paths:
        first = json.loads(path.read_text(encoding="utf-8"))
        second = json.loads((other / path.name).read_text(encoding="utf-8"))
        for text in corpus:
            a, b = exact(first[text]), exact(second[text])
            small_a = {m: v for m, v in a.items() if m.bit_count() <= 2}
            small_b = {m: v for m, v in b.items() if m.bit_count() <= 2}
            n = len(text.split())
            for size in (1, 2):
                for p, q in zip(
                    predict(n, small_a, size), predict(n, small_b, size), strict=True
                ):
                    if p[:3] != q[:3]:
                        raise AssertionError("Mismatched questions")
                    changes["checked"] += 1
                    changes["measured"] += check(p, a) != check(q, b)
                    changes["predicted"] += p.answer != q.answer
    print("Comparison", other, dict(changes))


def show(label: str, counts: Counter[tuple[int, str, str]]) -> None:
    """Print coverage and comparisons on the same questions."""
    print(label)
    for size in (1, 2):
        for rule in ("agreement", "chains", "open", "margin"):
            if counts[(size, rule, "n")]:
                print(
                    size,
                    rule,
                    {
                        k: v
                        for (s, r, k), v in counts.items()
                        if s == size and r == rule
                    },
                )


def report(paths: list[Path], paper: Path | None) -> None:
    """Summarize each model, pooling the repeated questions by sentence as well."""
    corpus = TRIALS[2:] if paper is None else sentences(paper)
    overall = Counter[tuple[int, str, str]]()
    net = dict.fromkeys(corpus, 0)
    for path in paths:
        records = json.loads(path.read_text(encoding="utf-8"))
        if paper is None:
            for text in TRIALS[:2]:
                scores = exact(records[text])
                unit = max(v.as_integer_ratio()[1] for v in records[text].values())
                for a in (2, 4, 6):
                    print(
                        path.stem,
                        text,
                        a,
                        *(interaction(scores, a, b) / unit for b in (1, 8)),
                    )
        total = Counter[tuple[int, str, str]]()
        for text in corpus:
            counts = trial(text, exact(records[text]))
            total.update(counts)
            net[text] += (
                counts[(2, "chains", "correct")] - counts[(2, "chains", "summed")]
            )
        show(path.stem, total)
        overall.update(total)
    show("All", overall)
    print(
        "Sentence wins, ties, losses against sum",
        *(sum(sign(v) == s for v in net.values()) for s in (1, 0, -1)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--paper", type=Path)
    parser.add_argument(
        "--against", type=Path, help="Compare a second measurement directory"
    )
    args = parser.parse_args()
    if args.against:
        compare_runs(
            args.paths,
            args.against,
            sentences(args.paper) if args.paper else TRIALS[2:],
        )
    else:
        report(args.paths, args.paper)
