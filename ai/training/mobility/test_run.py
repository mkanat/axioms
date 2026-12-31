"""Check the signed lookup and compare packed completions with direct counts."""

from __future__ import annotations

from collections import Counter
from itertools import product

from ai.training.mobility.pg19 import checkpoints, sample
from ai.training.mobility.run import (
    END,
    START,
    Matrix,
    Results,
    complete,
    conditions,
    merge,
)
from ai.training.mobility.scale import Projection, question, score


def check(actual: object, expected: object) -> None:
    """Show both results on failure."""
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_origins() -> None:
    """Keep repeated origins and punctuation distinct. Never cross a boundary."""
    matrix = Matrix([["a", "b", "a", "c", "."], ["d", "a", "b", "."]])
    check(matrix.bits, {"a": 0, "b": 1, "c": 2, "d": 3})
    check(matrix.at("a", 1), 0b0110)
    check(matrix.at("a", -1), 0b1010)
    check(matrix.at("a", -2), 1)
    check(matrix.at("a", 2), 1)
    check(matrix.at(".", 1), 0)
    check(matrix.at(START, 1), 0b1001)
    check(matrix.at(END, -2), 0b0110)
    check(matrix.at("unseen", -1), 0)
    row = ["a", "", "a", "c", "."]
    paired = dict(conditions(matrix, row, 1))
    check(paired["adjacent"], [0b0110, 0b1010])
    check(paired["edges"], [0b0011, 0b1010])
    row[1] = "hidden"
    check(dict(conditions(matrix, row, 1)), paired)


def test_direction() -> None:
    """Pooling distances to both boundaries can erase the direction of a pair."""
    rows = ["abc", "bca", "cab"]
    reverse = [row[::-1] for row in rows]

    def pairs(text: list[str], *, signed: bool) -> Counter[tuple[str, str, int]]:
        counts: Counter[tuple[str, str, int]] = Counter()
        for row in text:
            padded = [START, *row, END]
            for i, x in enumerate(padded):
                for j, y in enumerate(padded):
                    d = i - j if signed else abs(i - j)
                    counts[(x, y, d)] += 1
        return counts

    check(pairs(rows, signed=False), pairs(reverse, signed=False))
    for text, expected in [(rows, {-2, 1}), (reverse, {-1, 2})]:
        counts = pairs(text, signed=True)
        check({d for a, b, d in counts if (a, b) == ("b", "a")}, expected)


def test_projection() -> None:
    """Streaming requested columns must agree with all alignments at every step."""
    origins = list(product(["a", "c", ".", "unseen"], range(-4, 5)))
    projection = Projection(origins)
    rows: list[list[str]] = [list("ababc."), list("defgchijklm"), list("adacba.")]
    for i, row in enumerate(rows):
        projection.observe(row)
        matrix = Matrix(rows[: i + 1])
        for word, d in origins:
            check(projection.at(word, d), matrix.at(word, d))


def test_intersection() -> None:
    """Compare all four-column cases on three Masses, including empty columns."""
    for columns in product(range(8), repeat=4):
        counts = [sum(bool(bit & col) for col in columns) for bit in (1, 2, 4)]
        strict = sum(1 << i for i, n in enumerate(counts) if n == 4)
        best = sum(1 << i for i, n in enumerate(counts) if n == max(counts) and n)
        check(complete(list(columns)), (strict, best))


def test_case() -> None:
    """A consistent case must survive before merging variants for scoring."""
    matrix = Matrix([["the", "A"], ["a", "fence"]])
    columns = [matrix.at("the", 1), matrix.at("fence", -1)]
    strict, best = complete(columns)
    check(strict, 0)
    check(best, 0b0110)
    check(merge(best, [0, 2, 2, 3]), 0b0100)


def test_growth() -> None:
    """New candidate Masses must stay out of the fixed vocabulary control."""
    queries = [question(["x", "", "y"], 1, word) for word in ("a", "b", "c")]
    check(question(["x", "ignored", "y"], 1, "a"), queries[0])
    projection = Projection(queries[0][0])
    projection.observe(["x", "a", "y"])
    initial = (1 << len(projection.bits)) - 1
    projection.observe(["x", "b", "y"])
    results, unseen = score(projection, queries, initial)
    check(unseen, 1)
    check(results["radius1"].credits, [0.5, 0.5, 0])
    check(results["radius1/3-Masses"].credits, [1, 0, 0])
    left, _ = score(projection, queries[:1], initial)
    right, _ = score(projection, queries[1:], initial)
    for name, subtotal in left.items():
        subtotal.combine(right[name])
    check(left, results)


def test_sample() -> None:
    """Exclude all copies of duplicate text and reject incomplete book quotas."""
    rows = [
        ("pg1", i, f"left {word} right and away .", 1)
        for i, word in enumerate("abcdefghijkl")
    ]
    rows.append(rows[0])
    selected, count = sample(rows, ["LEFT B RIGHT AND AWAY ."])
    check(count, 10)
    check({word for _, word in selected["pg1"]}, set("cdefghijkl"))
    check(sample(rows, ["left c right and away .", "left b right and away ."]), ({}, 9))


def test_checkpoints() -> None:
    """Keep whole rows, never double count and freeze the first vocabulary."""
    groups = {"pg1": [question(["x", "", "y"], 1, "a")]}
    rows = iter(["x a y", "x b y .", "x c y"])
    observed = [
        (m.tokens, len(m.bits), initial.bit_count())
        for m, initial in checkpoints(groups, rows, (2, 3, 5, 10))
    ]
    check(observed, [(3, 3, 3), (3, 3, 3), (7, 4, 3), (10, 5, 3)])


def test_score() -> None:
    """A tie shares credit. An unseen answer and an abstention each score zero."""
    results = Results()
    for columns, original in [([7, 3], 1), ([7, 3], 0), ([0, 0], 4), ([0, 4], 4)]:
        strict, best = complete(columns)
        results.add(columns, strict, best, original)
    check(results.credits, [0.5, 0, 0, 0])
    check(results.best_credit, 1.5)
    check(results.empty_column, 2)
    check(results.sizes, [2, 2])


if __name__ == "__main__":
    test_origins()
    test_direction()
    test_projection()
    test_intersection()
    test_case()
    test_growth()
    test_sample()
    test_checkpoints()
    test_score()
