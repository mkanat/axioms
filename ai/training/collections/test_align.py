"""Check the signed geometry, evidence joins, recursion and scoring."""

from __future__ import annotations

from ai.training.collections.align import Frame, Intervals, Mobility
from ai.training.collections.order import rankings
from ai.training.collections.run import (
    Distances,
    Fills,
    compare,
    evaluate,
    frame,
    independent,
)

FRAME = Frame("x", "left", "right", "y")


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_width() -> None:
    """Resolve tied endpoint counts with other origins, respecting punctuation."""
    corpus = [("x", "left", ",", "right", "y"), ("left", "right")]
    data = Mobility(corpus, {FRAME})
    _check(data.counts(FRAME, 1), (1, 1, 1, 1))
    _check(data.counts(FRAME, 0), (1, 0, 0, 0))
    _check(data.widths(FRAME)["endpoints"], {0, 1})
    _check(data.widths(FRAME)["nearest"], {1})
    _check(data.widths(FRAME)["reversed"], {0, 1, 2, 3})
    _check(data.column(FRAME.pair, 1, 1), {})
    _check(frame(("x", "left", "hidden", "right", "y"), 1), FRAME)


def test_join() -> None:
    """Combine two partial rows only if the entire ordered interior matches."""
    rows = [("left", "a", "b"), ("a", "b", "right"), ("b", "a", "right")]
    spans = Intervals(rows, {FRAME.pair}, 2)
    _check(spans.between[FRAME.pair], {})
    _check(spans.join(FRAME.pair), {("a", "b"): (1, 1)})
    _check(Mobility(rows, {FRAME}).together, set())
    _check(Mobility([("right", "left")], {FRAME}).together, {FRAME.pair})


def test_move() -> None:
    """Use a placed Mass to support a slot whose original column was empty."""
    rows = [("left", "a"), ("a", "c", "right")] + [("a", "b"), ("b", "right")] * 2
    data = Mobility(rows, {FRAME})
    spans = Intervals(rows, {FRAME.pair}, 2)
    scores = compare(data, spans, FRAME, ("a", "b"))
    _check(scores["join"].count, 0)
    _check(scores["columns"].count, 0)
    _check(scores["priority"].hit, expected=True)
    _check(data.move(FRAME.pair, 2), {("a", "b")})
    reverse = Mobility([row[::-1] for row in rows], set())
    _check(reverse.move(("right", "left"), 2), {("b", "a")})


def test_retain() -> None:
    """Let an earlier origin overturn the stronger adjacent evidence at either end."""
    rows = [("left", "a"), ("a", "c", "right"), ("left", "e", "c"), ("left", "a")]
    rows += [("a", "b"), ("b", "right")] * 2
    data = Mobility(rows, {FRAME})
    _check(data.move(FRAME.pair, 2), {("a", "b")})
    _check(data.move(FRAME.pair, 2, earlier=((), ())), {("a", "c")})
    reverse = Mobility([row[::-1] for row in rows], set())
    _check(reverse.move(("right", "left"), 2, earlier=((), ())), {("c", "a")})


def test_order() -> None:
    """Distinguish order using only evidence external to both interior words."""
    corpus = [
        ("left", "a"),
        ("a", "c", "right"),
        ("left", "d", "b"),
        ("b", "right"),
    ]
    data = Mobility(corpus, {FRAME})
    best = rankings(data, FRAME.pair, ("x", "y"), ("b", "a"))
    _check(best["endpoints"], {("a", "b")})
    _check(best["interior"], {("a", "b"), ("b", "a")})
    _check(best["rotated"], best["interior"])


def test_columns() -> None:
    """Count the full Cartesian product even for an unseen interior."""
    rows = [("left", "a", "x", "right"), ("left", "b", "y", "right")]
    result = independent(Mobility(rows, {FRAME}), FRAME, ("a", "y"))
    _check((result.admitted, result.pool, result.count, result.hit), (True, 4, 4, True))


def test_scoring() -> None:
    """Split credit over ties, and give zero for an empty answer."""
    distances = Distances()
    distances.add({0, 1, 2, 3}, 2)
    _check((distances.exact, distances.binary), (0.25, 0.75))
    fills = Fills()
    fills.add(evaluate({"a": 1, "b": 1}, "b"), 0.5, unobserved=False)
    fills.add(evaluate({}, "c"), 1, unobserved=True)
    _check((fills.n, fills.answered, fills.ties), (2, 1, 1))
    _check((fills.credit, fills.joint), (0.5, 0.25))


if __name__ == "__main__":
    test_width()
    test_join()
    test_move()
    test_retain()
    test_order()
    test_columns()
    test_scoring()
    print("All seven checks passed.")
