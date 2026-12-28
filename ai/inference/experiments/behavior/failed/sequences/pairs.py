"""Check which judgments about adjacent pairs follow from individual words."""

from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import torch
from ai.inference.experiments.behavior.failed.sequences.forcing import (
    comparison,
    drawings,
    forced,
)
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.order import Span, triples
from ai.inference.experiments.behavior.failed.sequences.texts import FOX, PAPER
from ai.inference.experiments.compression.tokens.basis import (
    Fact,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.reduce import satisfies

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.sequences.gain import Scores
    from ai.inference.experiments.compression.tokens.basis import Basis


def individual(scores: Scores) -> tuple[Basis, list[int]]:
    """Measure only the single-word comparisons available in the sentence."""
    n = len(scores.rows)
    values = [
        -scores.gain(Span(i, i + 1), Span(j, j + 1))
        for i, j in combinations(range(n), 2)
    ]
    return reduce_facts(n, neighbors(n, values)), values


class Counts(NamedTuple):
    """Separate judgments forced by individual answers from raw model gains."""

    total: int
    agreement: int
    forced: int
    contrary: int
    adjusted: int
    gain_forced: int


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def agreement(scores: Scores, x: Span, y: Span, z: Span) -> int | None:
    """Infer from the two members at the anchor alone."""
    a, b = (Span(i, i + 1) for i in x.members())
    first = _sign(scores.gain(a, y) - scores.gain(a, z))
    second = _sign(scores.gain(b, y) - scores.gain(b, z))
    return None if first * second < 0 else first or second


def _adjusted(scores: Scores, raw: int, y: Span, z: Span) -> int:
    """Include the two within-pair terms when both alternatives are pairs."""
    if y.size() == 1:
        return raw

    def within(v: Span) -> int:
        return scores.gain(Span(v.start, v.start + 1), Span(v.start + 1, v.stop))

    return raw - within(y) + within(z)


def count(scores: Scores, size: int) -> Counts:
    """Check each consequence against the raw gains and one Euclidean drawing."""
    basis, values = individual(scores)
    total = agree = determined = contrary = changed = gain_forced = 0
    for x, y, z in triples(basis.n, size):
        total += 1
        form = comparison(basis.n, x.members(), y.members(), z.members())
        answer = forced(basis, form)
        raw = scores.gain(x, y) - scores.gain(x, z)
        direct = answer
        if size == 1:
            if (basic := agreement(scores, x, y, z)) is not None:
                agree += 1
                if answer != basic:
                    raise AssertionError("Agreement failed")
        else:
            additive = comparison(
                basis.n, x.members(), y.members(), z.members(), raw_gain=True
            )
            if additive.value(values) != raw:
                raise AssertionError("The word gains did not sum to the phrase gain")
            direct = forced(basis, additive)
        if direct is not None:
            if direct != _sign(raw):
                raise AssertionError("The raw gain ordering changed")
            gain_forced += 1
        adjusted = _adjusted(scores, raw, y, z)
        if adjusted != form.value(values):
            raise AssertionError("The adjusted score differs from the drawing")
        changed += _sign(raw) != _sign(adjusted)
        if answer is not None:
            determined += 1
            contrary += _sign(raw) != answer
            if _sign(adjusted) != answer:
                raise AssertionError("A forced answer changed in the drawing")
    return Counts(total, agree, determined, contrary, changed, gain_forced)


def fox(scores: Scores) -> None:
    """Check all three possible completions when the fox question is open."""
    basis, _ = individual(scores)
    form = comparison(4, (1, 2), (0,), (3,))
    decision = forced(basis, form)
    print("pair from individual answers", decision)
    if decision is None:
        for distances, target in zip(drawings(basis, form), (1, 0, -1), strict=True):
            if (
                not satisfies(basis, distances)
                or _sign(form.value(distances)) != target
            ):
                raise AssertionError("An alternative drawing failed")
            print("completion", target, distances)


def example(scores: Scores) -> None:
    """Verify the six-word counterexample using just the five specified judgments."""
    # In the example sentence, these words occur at positions 22 through 27.
    names = PAPER.split()[22:28]
    sub = type(scores)(tuple(row[22:29] for row in scores.rows[22:28]), scores.scale)
    _, values = individual(sub)
    edges = list(combinations(range(6), 2))
    facts = []
    for closer, farther in (
        ((0, 4), (4, 5)),
        ((0, 5), (0, 3)),
        ((1, 4), (1, 2)),
        ((1, 5), (1, 3)),
        ((2, 3), (0, 2)),
    ):
        a, b = edges.index(closer), edges.index(farther)
        if values[a] >= values[b]:
            raise AssertionError("A measured individual answer changed")
        print(
            tuple(names[i] for i in closer),
            tuple(names[i] for i in farther),
            -values[a] / scores.scale,
            -values[b] / scores.scale,
        )
        facts.append(Fact(a, b))
    proof = reduce_facts(6, facts)
    form = comparison(6, (0, 1), (2, 3), (4, 5))
    if forced(proof, form) != -1:
        raise AssertionError("The five judgments must force the last pair")
    for i in range(len(facts)):
        if forced(reduce_facts(6, facts[:i] + facts[i + 1 :]), form) is not None:
            raise AssertionError("A smaller set of individual answers sufficed")
    x, y, z = Span(0, 2), Span(2, 4), Span(4, 6)
    print("measured", float(sub.strength(x, y)), float(sub.strength(x, z)))
    if sub.strength(x, y) <= sub.strength(x, z):
        raise AssertionError("The counterexample changed")


def run(path: Path, dtype: torch.dtype, *, check_prefixes: bool) -> None:
    """Use the local model and keep all word occurrences distinct."""
    reader = Reader.load(path, dtype)
    print(path.name, flush=True)
    fox(reader.measure(FOX))
    scores = reader.measure(PAPER)
    for size in (1, 2):
        print(size, count(scores, size), flush=True)
    if path.name == "instruct":
        example(scores)
    if check_prefixes:
        separate = reader.one_at_a_time(PAPER)
        for size in (1, 2):
            changed = sum(
                _sign(scores.gain(x, y) - scores.gain(x, z))
                != _sign(separate.gain(x, y) - separate.gain(x, z))
                for x, y, z in triples(len(scores.rows), size)
            )
            print(
                "separate",
                size,
                "raw choice differences",
                changed,
                count(separate, size),
                flush=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--float64", action="store_true")
    parser.add_argument("--check-prefixes", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    for directory in args.directories:
        run(
            directory,
            torch.float64 if args.float64 else torch.float32,
            check_prefixes=args.check_prefixes,
        )
