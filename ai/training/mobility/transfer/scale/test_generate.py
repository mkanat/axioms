"""Independent checks on signed-position transfer."""

from __future__ import annotations

from unittest import TestCase

from ai.training.mobility.transfer.scale.generate import Matrix, Slot
from ai.training.mobility.transfer.scale.report import tail


class Transfer(TestCase):
    """Use small transparent test corpora."""

    def check(self, actual: object, expected: object) -> None:
        """Compare values even when assertions are disabled."""
        if actual != expected:
            self.fail(f"{actual!r} differs from {expected!r}")

    def test_joint(self) -> None:
        """Differentiate co-observation, marginal evidence, and missing evidence."""
        slot = Slot("doc", 0, 1, ["L", "a", "R"])
        matrix = Matrix({"b"}, [slot])
        matrix.observe(["R", "b", "L"])
        self.check(matrix.sight(slot, "b"), "new")
        matrix.observe(["L", "b"])
        matrix.observe(["b", "R"])
        self.check(matrix.sight(slot, "b"), "separate")
        matrix.observe(["L", "b", "R"])
        self.check(matrix.sight(slot, "b"), "joint")
        self.check(matrix.rows["b"], {"+L", "-R", "-L", "+R"})

    def test_direct(self) -> None:
        """Match literal set intersections across a byte boundary and ties."""
        matrix = Matrix({"a", "b", "c", "d", "e"}, [])
        for word, size in zip("abcde", (300, 150, 150, 500, 502), strict=True):
            for j in range(size):
                matrix.observe([str(j), word, "."])
        choices = matrix.choices()
        for a, row in matrix.rows.items():
            for rule, result in choices[a].items():
                candidates = sorted(
                    w
                    for w, r in matrix.rows.items()
                    if w != a
                    and (
                        rule == "free"
                        or (len(r) <= 2 * len(row) and len(row) <= 2 * len(r))
                    )
                )
                best = max(candidates, key=lambda b: len(row & matrix.rows[b]))
                self.check(result.b, best)
                self.check(result.shared, len(row & matrix.rows[best]))

    def test_power(self) -> None:
        """Check the planned one-sided binomial rejection rule."""
        self.check(tail(96, 0.05, 10) < 0.05, expected=True)
        self.check(tail(96, 0.15, 10) > 0.9, expected=True)
