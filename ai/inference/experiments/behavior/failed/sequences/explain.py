"""Explain a single phrase comparison using individual judgments and a separate check."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.sequences.estimate import estimates
from ai.inference.experiments.behavior.failed.sequences.forcing import (
    comparison,
    drawings,
    forced,
    search,
)
from ai.inference.experiments.behavior.failed.sequences.order import Span
from ai.inference.experiments.behavior.failed.sequences.trial import (
    exact,
    interaction,
    mask,
    sign,
)
from ai.inference.experiments.compression.tokens.basis import (
    Fact,
    incident,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.reduce import satisfies

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.sequences.forcing import Form
    from ai.inference.experiments.compression.tokens.basis import Basis


def locate(words: list[str], phrase: str) -> Span:
    """Find a word or adjacent pair, with @i or @i+j for ambiguous occurrences."""
    if phrase.startswith("@"):
        i, _, length = phrase[1:].partition("+")
        span = Span(int(i), int(i) + int(length or "1"))
        if span.size() in {1, 2} and span.stop <= len(words):
            return span
    else:
        pieces = phrase.split()
        choices = [
            Span(i, i + len(pieces))
            for i in range(len(words))
            if words[i : i + len(pieces)] == pieces
        ]
        if len(choices) == 1 and len(pieces) in {1, 2}:
            return choices[0]
    raise ValueError(
        "Choose one word or pair. Use @0 for the first word or @0+2 for the first pair."
    )


def premises(n: int, small: dict[int, int], form: Form) -> Basis:
    """Use only ordinary answers. If asking one of them, withhold it."""
    if any(m.bit_count() > 2 for m in small):
        raise ValueError("Use individual evidence only")
    distances = [
        -interaction(small, 1 << i, 1 << j) for i, j in combinations(range(n), 2)
    ]
    if len(form.plus) > 1:
        return reduce_facts(n, neighbors(n, distances))
    target = {form.plus[0], form.minus[0]}
    facts = []
    for row in incident(n):
        for i, j in combinations(row, 2):
            if {i, j} != target:
                a, b = sorted((i, j), key=distances.__getitem__)
                facts.append(Fact(a, b, equal=distances[a] == distances[b]))
    return reduce_facts(n, facts)


def proof(words: list[str], basis: Basis, form: Form, answer: int | None) -> list[str]:
    """Return chains of distances, verifying alternative drawings if open."""
    if answer is None:
        for drawing, want in zip(drawings(basis, form), (1, 0, -1), strict=True):
            if not satisfies(basis, drawing) or sign(form.value(drawing)) != want:
                raise AssertionError("Invalid completion")
        return ["Open. Verified drawings for all three answers."]
    oriented = form.reversed() if answer < 0 else form
    match = search(basis, oriented).pairs
    if match is None:
        raise AssertionError("Missing proof")
    labels = [
        f"{word}@{i}" if words.count(word) > 1 else word for i, word in enumerate(words)
    ]
    edges = [
        f"({labels[i]}, {labels[j]})" for i, j in combinations(range(len(words)), 2)
    ]
    output = []
    for (a, b), copies in Counter(match).items():
        line = edges[a]
        for f in basis.proof(a, b):
            line += (" = " if f.equal else " < ") + edges[f.second]
        output.append(line if copies == 1 else f"{copies} times {line}")
    return output


def explain(
    text: str, row: dict[str, float], anchor: str, left: str, right: str
) -> list[str]:
    """Display the premises of a forced answer or verify three possible completions."""
    words = text.split()
    x, y, z = (locate(words, phrase) for phrase in (anchor, left, right))
    form = comparison(len(words), x.members(), y.members(), z.members())
    small = exact({k: v for k, v in row.items() if int(k).bit_count() <= 2})
    basis = premises(len(words), small, form)
    names = {1: y.text(words), -1: z.text(words), 0: "tie"}
    output = [text, f"Does [{x.text(words)}] favor [{names[1]}] or [{names[-1]}]?"]
    answer = forced(basis, form)
    output.extend(proof(words, basis, form, answer))
    if answer is not None:
        output.append(
            f"Forced by individual comparisons of distances -> {names[answer]}"
        )
    if x.size() == y.size() == 2:
        choices = estimates(len(words), small)[mask(x)]
        estimate = sign(choices[mask(y)].score() - choices[mask(z)].score())
        output.append(f"Estimated with the partial correction -> {names[estimate]}")
    output.extend(measured(row, (x, y, z), names, answer))
    return output


def measured(
    row: dict[str, float],
    spans: tuple[Span, Span, Span],
    names: dict[int, str],
    answer: int | None,
) -> list[str]:
    """Look up the withheld measurements after prediction if they are present."""
    x, y, z = spans
    scores = exact(row)
    if mask(x) | mask(y) not in scores or mask(x) | mask(z) not in scores:
        return ["No joint deletion measurement supplied."]
    unit = max(v.as_integer_ratio()[1] for v in row.values())
    first, second = (interaction(scores, mask(x), mask(v)) for v in (y, z))
    actual = sign(first - second)
    output = [
        f"Measured interactions {first / unit:.6f} and {second / unit:.6f} -> {names[actual]}"
    ]
    if answer is not None and actual != answer:
        output.append("The measurement contradicts the Collection prediction.")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sentence")
    parser.add_argument("anchor")
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument(
        "--data", type=Path, default=Path(__file__).with_name("smol-fox.json")
    )
    args = parser.parse_args()
    recorded = json.loads(args.data.read_text(encoding="utf-8"))
    if args.sentence not in recorded:
        parser.error(
            "No measurements for this sentence. Use --data with a file from interactions."
        )
    try:
        print(
            *explain(
                args.sentence,
                recorded[args.sentence],
                args.anchor,
                args.left,
                args.right,
            ),
            sep="\n",
        )
    except ValueError as error:
        parser.error(str(error))
