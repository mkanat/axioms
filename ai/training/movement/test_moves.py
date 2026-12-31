"""Check witness direction, signed displacement, and preservation of Collections."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.movement.moves import (
    Movement,
    common_ending,
    matched,
    reversed_orders,
    stationary,
    support,
)
from ai.training.movement.run import exchanges, sample

if TYPE_CHECKING:
    from ai.training.movement.moves import Witnesses


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_omission() -> None:
    """The two interpretations of one swap need separate witnesses."""
    frames: Witnesses = {}
    reversed_orders({"they quickly ran home", "they ran quickly home"}, frames)
    _check(stationary(frames, {"we ran home"}), {})
    shifts = stationary(frames, {"they ran home"})
    _check(shifts, {("quickly", "ran"): {("they", "home")}})


def test_block() -> None:
    """A two-word Collection stays in order on either side."""
    frames: Witnesses = {}
    reversed_orders({"which in turn led to", "which led in turn to"}, frames)
    _check(support(stationary(frames, {"which led to"})), {"in turn": 1})
    _check(support(stationary(frames, {"which in turn to"})), {"led": 1})
    outputs = {c.swap() for c in exchanges("r", "Which in turn led to .")}
    _check("Which led in turn to ." in outputs, expected=True)
    _check("Which led turn in to ." in outputs, expected=False)


def test_different_flanks() -> None:
    """Independent positions cannot witness an intact swap."""
    frames: Witnesses = {}
    reversed_orders({"x a b y", "z b a y", "x b a w"}, frames)
    _check(frames, {})
    _check(list(exchanges("r", "A B , C D")), [])
    _check(list(exchanges("r", "x a a y")), [])


def test_order() -> None:
    """Sort by distinct frames per use, keeping narrow evidence out."""
    shifts = Counter({"ran": 2, "slowly": 3, "rarely": 6, "often": 4})
    counts = Counter({"ran": 4, "slowly": 10, "rarely": 24, "often": 40})
    leaders = Movement({}, shifts, counts).leading()
    _check(leaders, ["slowly", "rarely", "often"])
    _check(common_ending(leaders), "ly")
    _check(common_ending(["stir", "sir", "see"]), "ir")


def test_exposure() -> None:
    """Remove already mobile words, preserve exact counts, and use audit bands."""
    counts = Counter(
        {"daily": 8, "chief": 8, "free": 8, "busy": 9, "early": 9, "only": 9}
    )
    training = Movement({}, Counter({"only": 1}), counts)
    audit = Movement(
        {},
        Counter({"daily": 1, "chief": 1, "busy": 1}),
        Counter({"daily": 3, "chief": 4, "free": 2, "early": 1, "busy": 2}),
    )
    _check(matched(training, audit, "ly", exposed=False), (1, 2, 1.5, 0))
    _check(matched(training, audit, "ly", exposed=True), (1, 1, 0.0, 0))


def test_selection() -> None:
    """Exact direction and pivot take precedence over the nearest count."""
    counts = Counter({"quickly": 9, "near": 10, "far": 5, "exact": 9})
    training = Movement({}, Counter(), counts)
    transfer = next(exchanges("a", "x quickly moved y"))
    near = next(exchanges("b", "x near moved y"))
    far = next(exchanges("c", "x far moved y"))
    wrong_pivot = next(exchanges("d", "x exact stopped y"))
    wrong_direction = list(exchanges("e", "x moved exact y"))[1]
    same_source = next(exchanges("a", "x exact moved y"))
    choices = {
        "transfer": [transfer],
        "control": [wrong_pivot, wrong_direction, same_source, far, near],
        "direct": [],
        "phrase": [],
    }
    selected = sample(choices, training)
    _check(selected["transfer"], [transfer])
    _check(selected["control"], [near])


if __name__ == "__main__":
    test_omission()
    test_block()
    test_different_flanks()
    test_order()
    test_exposure()
    test_selection()
