"""Infer Collection preferences for a single fixed pair of references."""

from __future__ import annotations

import argparse
import csv
import json
from functools import cache
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.inference.experiments.behavior.failed.landmarks.projection import locate

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence
    from fractions import Fraction

    from ai.inference.experiments.behavior.failed.landmarks.projection import (
        Interval,
        Mark,
    )

type Query = tuple[int, int] | tuple[int, int, int]


def collections(n: int) -> Iterator[Query]:
    """List (X,Y) and ((X,Y),Z), with distinct individual occurrences."""
    for i, j in combinations(range(n), 2):
        yield i, j
        for k in range(n):
            if k not in {i, j}:
                yield i, j, k


def predict(bounds: Sequence[Interval], query: Query) -> int | None:
    """Infer a sign only if it holds throughout all the supplied intervals."""
    i, j, *rest = query
    interval = bounds[i].join(bounds[j])
    if rest:
        interval = interval.join(bounds[rest[0]])
    return interval.choice()


class Contrast(NamedTuple):
    """Use one signed position per occurrence to compare marks with the references."""

    bounds: tuple[Interval, ...]
    bits: int

    def weights(self) -> list[Fraction]:
        """Put the decision threshold at zero and the two references at -1 and 1."""
        return [p.low + p.high - 1 for p in self.bounds]


def score(weights: Sequence[Fraction], query: Query) -> Fraction:
    """Execute the scalar model, without access to the original representations."""
    i, j, *rest = query
    value = (weights[i] + weights[j]) / 2
    return (value + weights[rest[0]]) / 2 if rest else value


def fit(
    individuals: Sequence[Callable[[Mark, Mark, Mark], int]], *, max_bits: int = 24
) -> Contrast:
    """Ask about just one individual at a time, refining only unresolved cases."""
    if len(individuals) < 2 or max_bits < 1:
        raise ValueError("Expected at least two occurrences and positive precision")
    # Each interface can see only its own X and the two shared references.
    # Memoize earlier questions when continuing the same bisection.
    ask = [cache(question) for question in individuals]
    bounds = [locate(f, bits=1) for f in ask]
    remaining = list(collections(len(bounds)))
    bits = 1
    while bits < max_bits:
        remaining = [q for q in remaining if predict(bounds, q) is None]
        if not remaining:
            break
        bits += 1
        for i in sorted({x for q in remaining for x in q}):
            bounds[i] = locate(ask[i], bits=bits)
    return Contrast(tuple(bounds), bits)


def replay(transcripts: Sequence[str]) -> Contrast:
    """Regenerate every question from previous answers, with one stream per X."""
    streams = [iter(text) for text in transcripts]

    def reader(stream: Iterator[str]) -> Callable[[Mark, Mark, Mark], int]:
        def ask(_x: Mark, _a: Mark, _b: Mark) -> int:
            letter = next(stream, "")
            if letter not in {"L", "=", "R"}:
                raise ValueError("Invalid or truncated comparison transcript")
            return "L=R".index(letter) - 1

        return ask

    fitted = fit([reader(stream) for stream in streams])
    if any(next(stream, None) is not None for stream in streams):
        raise ValueError("Unexpected answers after the last question")
    return fitted


def main() -> None:
    """Show the score of a Collection using only the saved comparison answers."""
    path = Path(__file__).with_name("answers.json")
    saved: dict[str, list[str]] = json.loads(path.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", choices=saved.keys())
    parser.add_argument("indices", nargs="+", type=int, choices=range(1, 17))
    args = parser.parse_args()
    if len(args.indices) not in {2, 3} or len(set(args.indices)) != len(args.indices):
        parser.error("Choose two or three distinct occurrence numbers")
    learned = replay(saved[args.word])
    weights = learned.weights()
    i, j, *rest = [x - 1 for x in args.indices]
    query: Query = (i, j, rest[0]) if rest else (i, j)
    answer = predict(learned.bounds, query)
    if answer is None:
        parser.error("These comparisons do not settle this Collection")

    # The labels and sentences are needed only to display the result.
    source = path.parent.parent / "senses" / "held_out.csv"
    with source.open(encoding="utf-8") as file:
        examples = [row for row in csv.DictReader(file) if row["token"] == args.word]
    positive, negative = dict.fromkeys(row["sense"] for row in examples)
    for index in query:
        print(index + 1, examples[index]["prefix"], args.word, weights[index])
    print("Collection score", score(weights, query))
    print("Closer reference", {-1: negative, 0: "tie", 1: positive}[answer])


if __name__ == "__main__":
    main()
