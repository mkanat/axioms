"""Small, corpus-independent checks of evidence and signed placement."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest import TestCase

from ai.training.logical.direction import order
from ai.training.logical.run import (
    Probe,
    assignment,
    evaluate,
    index,
    observe,
    realign,
    separate,
)


def check(actual: object, expected: object) -> None:
    """Show the observed value on failure, even under optimized Python."""
    if actual != expected:
        raise AssertionError(f"Expected {expected!r}, got {actual!r}")


class LogicalTests(TestCase):
    """Use repeated tokens and multiple rows belonging to the same source."""

    @override
    def setUp(self) -> None:
        """Prepare two direct rows and several indirect ones."""
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "train.txt"
        self.path.write_text(
            "x u x u hide\nv y hide\nx bridge\nu bridge\ny friend\nv friend\n"
            "y friend\nv friend\nx next\nnext y\n",
            encoding="utf-8",
        )
        self.path.with_suffix(".ids").write_text(
            "a\nb\nc\nc\nd\ne\nd\ne\nf\ng\n", encoding="utf-8"
        )
        self.probe = Probe("actor", "x", "y", "u", "v", -1, "")
        self.terms = {"x", "y", "u", "v"}

    def test_links(self) -> None:
        """No direct row, and in the strict test no shared document, survives."""
        with self.path.open("rb") as stream:
            result = evaluate(stream, index(self.path, self.terms), self.probe)
            profiles, _, _, removed = observe(
                stream, index(self.path, self.terms, documents=True), self.probe
            )
        check(result.counts["exact"], [1, 0, 0, 0])
        check(result.counts["any"], [1, 1, 0, 0])
        check(result.counts["shared"], [1, 1, 0, 0])
        check(result.counts["repeat"], [0, 1, 0, 0])
        check(removed["hide"], 2)
        check(removed["bridge"], 2)
        check(profiles["x"].rows, {"next": 1})

    def test_roles(self) -> None:
        """A common substitute can bridge the two missing role observations."""
        data = index(self.path, self.terms | {"middle"})
        with self.path.open("rb") as stream:
            check(order(stream, data, "x", "middle", "y"), (0, 0, 1))
            check(order(stream, data, "y", "middle", "x"), (0, 0, -1))

    def test_origin_context(self) -> None:
        """Keep both flanks of a repeated use and reject a reversal."""
        lines = "x a signal b\nu a signal b\ny c sound d\nv d sound c\n"
        self.path.write_text(lines * 2, encoding="utf-8")
        self.path.with_suffix(".ids").write_text("a\n" * 8, encoding="utf-8")
        data = index(self.path, self.terms)
        with self.path.open("rb") as stream:
            result = evaluate(stream, data, self.probe)
            retained = realign(stream, data, result)
        check(retained["both"], [["signal"], [], [], []])
        check("sound" in retained["side"][1], expected=False)
        check("sound" in retained["opposite"][1], expected=True)

    @staticmethod
    def test_choices() -> None:
        """Check tie handling and the crossed ordering of the alternatives."""
        check(assignment([1, 2, 2, 1]), 0)
        check(assignment([1, 1, 0, 99]), 1)
        check(separate([3, 4, 4, 1], [12, 4, 12, 4]), (0, 1))
