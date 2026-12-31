"""Small alignment and termination checks, with no corpus dependency."""

from __future__ import annotations

from itertools import pairwise, product

from ai.training.continuation.matrix import END, Matrix
from ai.training.continuation.run import reachable


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_admission() -> None:
    """A rare alignment may lose to a repeated response one tier down."""
    matrix = Matrix([("a", "x", "v"), ("b", "x", "w"), ("c", "x", "w")])
    choices = matrix.choices(("a", "x"))
    _check(choices["best"], ("v",))
    _check(choices["repeated"], ("w",))
    _check(matrix.choices(("missing",)), {})
    _check(matrix.choices(("w",))["repeated"], (END,))
    _check(matrix.free(END), ())
    _check(matrix.free("x"), ("x", "w"))
    _check(matrix.bounded(("w",), END, 0)["pair"], ())


def test_recombination() -> None:
    """Shared observations can compose a new ending while preserving End."""
    matrix = Matrix(
        [
            ("a", "x", "m", "n", "p"),
            ("b", "y", "m", "r", "q"),
            ("c", "z", "m", "r", "q"),
            ("u", "r", "f"),
            ("v", "r", "f"),
            ("w", "r", "f"),
        ]
    )
    results = matrix.bounded(("a", "x"), "m", 3)
    _check(results["shared"], ("m", "r", "f"))
    _check(reachable(matrix, "x", results["shared"])["shared"], 1)
    _check(reachable(matrix, "x", results["shared"])["pair"], 0)
    _check(matrix.seen_ending(results["shared"]), expected=False)
    _check(results["pair"], ("m", "n", "p"))
    _check(matrix.seen_ending(results["pair"]), expected=True)


def test_distinct_witnesses() -> None:
    """An adjacent Mass and a distance to End can come from different rows."""
    matrix = Matrix([("x", "a", "y", "z"), ("b", "a", "t"), ("a", "t"), ("t", "w")])
    results = matrix.bounded(("x",), "a", 3)
    _check(results["separate"], ("a", "t", "w"))
    _check(reachable(matrix, "x", results["separate"])["separate"], 1)
    _check(reachable(matrix, "x", results["separate"])["shared"], 0)
    _check(results["shared"], ("a", "y", "z"))


def test_possible_pair() -> None:
    """Two overlapping triples can admit an unseen ending under Pair."""
    matrix = Matrix([("x", "a", "b", "c", "y"), ("z", "b", "c", "d")])
    tail = ("a", "b", "c", "d")
    _check(matrix.bounded(("x",), "a", 4)["pair"], tail)
    _check(reachable(matrix, "x", tail)["pair"], 1)


def test_change_origin() -> None:
    """An earlier Mass can agree on both sides outside the matched Collection."""
    matrix = Matrix(
        [
            ("a", "by", "one", "."),
            ("b", "by", "two", "."),
            ("u", "b", "v"),
            ("u", "c", "v"),
        ]
    )
    _check(
        matrix.short(("c", "by")),
        {"brief": ("one", "."), "mobile": ("two", ".")},
    )
    _check(matrix.short(("unknown",)), {})


def test_start() -> None:
    """A closer ending at the wrong absolute position must drop out."""
    matrix = Matrix([("u", "a", "x", "."), ("b", "x", "c", ".")])
    _check(matrix.seen_span(("a", "x")), expected=True)
    _check(matrix.seen_span(("x", "b")), expected=False)
    _check(
        matrix.start(("a", "x")),
        {"anywhere": (".",), "start": ("c", "."), "start_pair": ("c", ".")},
    )
    _check(matrix.start(("x",)), {})


def test_walks() -> None:
    """Check every admitted start against the actual signed observations."""
    rows = [("a", "b", "a", "b", "a"), ("a", "c", "b"), ("b", "a", "c")]
    matrix = Matrix(rows)
    _check(matrix.free("b"), None)
    for prefix in product("abc", repeat=3):
        for first in matrix.choices(prefix)["repeated"]:
            size = matrix.distances(prefix, first)["origins"]
            for output in matrix.bounded(prefix, first, size).values():
                _check(len(output), size)
                _check((*output, END)[0], first)
                for a, b in pairwise((prefix[-1], *output, END)):
                    _check(b in matrix.after[a], expected=True)
                for d, word in enumerate(reversed(output)):
                    _check(d in matrix.positions[word], expected=True)


if __name__ == "__main__":
    test_admission()
    test_recombination()
    test_distinct_witnesses()
    test_possible_pair()
    test_change_origin()
    test_start()
    test_walks()
    print("All checks passed.")
