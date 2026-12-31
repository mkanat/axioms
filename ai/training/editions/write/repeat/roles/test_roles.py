# ruff: file-ignore[pytest-unittest-assertion]
"""Check reciprocal forms, independent observations and nested changes of origin."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.write.repeat.cases import Case, Question, split_words
from ai.training.editions.write.repeat.roles.matrix import (
    EndChange,
    Matrix,
    Place,
    analogies,
    train,
)
from ai.training.editions.write.repeat.roles.run import (
    ARMS,
    Interventions,
    Request,
    command,
    compile_tools,
)
from ai.training.editions.write.repeat.run import Response


class Origins(unittest.TestCase):
    """Use small tables with explicit answers and equal counts."""

    def test_mutual(self) -> None:
        """Require the most frequent other form to point back."""
        table = Matrix()
        table.partners["x"] = {
            "y": Counter(y=9, z=2),
            "z": Counter(y=2, m=3),
            "m": Counter(z=3),
        }
        self.assertEqual(table.other("x", "y"), "")
        self.assertEqual(table.other("x", "z"), "m")
        table.partners["x"]["z"]["m"] = 2
        self.assertEqual(table.other("x", "z"), "")

    def test_union(self) -> None:
        """One observation matching both immediate positions still counts once."""
        t = Matrix(partners={"x": {"y": Counter(z=2), "z": Counter(y=2)}})
        p = Place("x", "y", "l", "r")
        for a, b in (("l", "r"), ("l", ""), ("", "r")):
            t.local[("x", a, b)]["z"] = 1
        self.assertEqual(t.pointer(p).word, "y")
        t.local[("x", "l", "")]["z"] += 1
        self.assertEqual(t.pointer(p).word, "z")
        self.assertEqual(t.pointer(p).count, 2)

    def test_distance(self) -> None:
        """Use the most specific shared endings with at least two distinct witnesses."""
        words = {
            "fine": Counter(finex=1),
            "pine": Counter(pinex=2),
            "read": Counter(readq=2),
            "feel": Counter(feelq=3),
            "seat": Counter(seatq=1),
        }
        by_position = analogies("line", words)
        self.assertEqual(
            (by_position.result, by_position.depth, by_position.hits), ("linex", 3, 2)
        )
        self.assertEqual(analogies("line", words, depth=0).result, "lineq")

    def test_distinct(self) -> None:
        """A single source form and the query itself never force another spelling."""
        words = {"fine": Counter(finex=50), "line": Counter(linex=10)}
        self.assertEqual(analogies("line", words).result, "")
        words["pine"] = Counter(pinex=1, pineq=1)
        self.assertEqual(analogies("line", words).result, "")

    def test_end(self) -> None:
        """Preserve the required ending and the two aligned initial letters."""
        change = EndChange.observe("merry", "merrier")
        self.assertEqual(change, EndChange("y", "ier"))
        self.assertEqual(change.apply("happy"), "happier")
        self.assertEqual(change.apply("by"), "")
        self.assertEqual(change.apply("bright"), "")

    def test_complete(self) -> None:
        """Start over at an altered word and carry on to End."""
        raw = (
            "\n".join(
                f"x clip brown grey x {w} now .\ty clip brown grey z {w}s now ."
                for w in ("dance", "prance", "chance")
            )
            + "\n"
        )
        q = Question(
            0,
            4,
            0,
            4,
            split_words("x clip brown grey x glance now ."),
            split_words("y clip brown grey"),
        )
        t = Case(0, "near", q, ())
        with TemporaryDirectory() as tmp:
            base, exe = compile_tools(Path(tmp))
            source, lex = Path(tmp) / "train", Path(tmp) / "lexical"
            source.write_text(raw, encoding="utf-8")
            lex.write_text("y z\n", encoding="utf-8")
            old = Response.parse(command([base, source, lex], q.message()), t)
            table = train(raw, command([exe, source, "align"]), {"x"})
            plans, trace = Interventions(table).plans(Request(q, old))
            self.assertNotEqual(trace, "-")
            letters = plans[ARMS.index("letters")]
            result = command([exe, source, "finish"], letters.prompt)
            self.assertEqual(result.strip(), "y clip brown grey z glances now . [End]")


if __name__ == "__main__":
    unittest.main()
