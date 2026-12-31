# ruff: file-ignore[pytest-unittest-assertion]
"""Test an earlier occurrence as an origin and later evidence as a separate judgment."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.write.repeat.cases import (
    Case,
    Question,
    Truth,
    positions,
    requests,
    split_words,
)
from ai.training.editions.write.repeat.controlled import History, Key
from ai.training.editions.write.repeat.run import ARMS, Response, compile_program
from ai.training.editions.write.repeat.score import Context, Hit
from ai.training.editions.write.run import END


class Cases(unittest.TestCase):
    """Keep construction and grading distinct."""

    def test_first_and_second(self) -> None:
        """Do not skip to a third occurrence if the second is too close."""
        x = split_words("x a x . b a x a b . a")
        self.assertEqual(list(positions(x)), [(1, 5), (4, 8)])

    def test_visible(self) -> None:
        """Do not let the future of an opening determine the local question."""
        x = split_words("x a b c d e x f g")
        y = split_words("m a b c d e n f g")
        z = split_words("m a b c d e n o f g")
        a = list(requests(x, y, 0))
        b = list(requests(x, z, 1))
        self.assertEqual([c.kind for c in a], ["free", "early", "near"])
        self.assertEqual([c.q.message() for c in a], [c.q.message() for c in b])
        self.assertEqual([c.locate() for c in a], [Truth(0, 6)] * 3)
        self.assertEqual([c.locate() for c in b], [None] * 3)

    def test_duplicate(self) -> None:
        """Reject an ambiguous second occurrence, even at a plausible location."""
        x = split_words("x a b c d e x f g")
        y = split_words("m a b c d e n f g d e")
        self.assertEqual([c.locate() for c in requests(x, y, 0)], [None] * 3)

    def test_future(self) -> None:
        """A forecast at a different index may still answer the right question."""
        gold = ("c", "d", "e", "f", "g", "h", "i", END)
        c = Context(
            free=False,
            active=True,
            reached=True,
            voted=True,
            correct_prior=True,
            noisy=True,
            reference=gold,
            at=1,
            current=2,
        )
        self.assertEqual(
            Hit.obtain(c, ("a", "b", *gold[1:])), Hit(word=True, two=True, six=True)
        )
        self.assertEqual(
            Hit.obtain(c._replace(current=-1), gold),
            Hit(word=False, two=False, six=False),
        )

    def test_sign(self) -> None:
        """An occurrence later in a training row does not give earlier evidence."""
        h = History()
        h.enter(("x", "z", "q", "v", "x", "c"), {"x"})
        self.assertIn(("z", "q"), h.pairs)
        self.assertIn((Key("x", "x", "c"), 4), h.offsets)
        self.assertNotIn((Key("x", "x", "c"), 3), h.offsets)
        self.assertNotIn(Key("x", "x", "z"), h.ordered)


class Writer(unittest.TestCase):
    """Compare the repeated X against unrestricted examples and a wrong earlier word."""

    def test_votes(self) -> None:
        """Read a second X differently while all six preceding symbols stay fixed."""
        fixed = "v w g h i j k l"
        source = f"x {fixed} x write more ."
        rows = [f"{source}\ta {fixed} c write more ."] * 2 + [
            f"{source}\tb {fixed} d write more ."
        ] * 3
        tests = []
        x = split_words(source)
        for prefix in ("a", "b", "unseen", "a longer"):
            y = split_words(f"{prefix} {fixed}")
            tests.append(Case(0, "near", Question(0, 9, 0, 9, x, y), ()))
        # Move both occurrences one place further apart.
        tests[-1] = Case(
            0,
            "near",
            Question(
                0,
                10,
                0,
                10,
                (x[0], *x[1:3], "longer", *x[3:]),
                split_words("a v w longer g h i j k l"),
            ),
            (),
        )
        with TemporaryDirectory() as tmp:
            exe = compile_program(Path(tmp))
            train = exe.with_name("train")
            lex = exe.with_name("lex")
            train.write_text("\n".join(rows) + "\n", encoding="utf-8")
            lex.write_text("a b c d\n", encoding="utf-8")
            output = subprocess.run(
                [exe, train, lex],
                input="".join(t.q.message() for t in tests),
                capture_output=True,
                check=True,
                encoding="utf-8",
            )
        result = []
        for reply, case in zip(output.stdout.splitlines(), tests, strict=True):
            r = Response.parse(reply, case)
            result.append(
                {k: y[r.current] for k, y in zip(ARMS, r.answer, strict=True)}
            )
        self.assertEqual([s["base"] for s in result], ["d"] * 4)
        self.assertEqual([s["memory"] for s in result], ["c", "d", "d", "c"])
        self.assertEqual([s["distance"] for s in result], ["c", "d", "d", "d"])
        self.assertEqual([s["repeated"] for s in result], ["d"] * 4)
        self.assertEqual([s["carry"] for s in result], ["a", "b", "d", "a"])


if __name__ == "__main__":
    unittest.main()
