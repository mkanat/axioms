# ruff: file-ignore[pytest-unittest-assertion]
"""Rebuild tiny position ledgers and check both writing procedures."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import build
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, letters, vocabulary
from ai.training.prose.returns.shorter.run import directory
from ai.training.prose.run import compile_program

FACTS = Struct("<255I")
REOPENED = Struct("<58I")
REVERSE = Struct("<23I")
type Record = tuple[int, ...]


class TestShorter(unittest.TestCase):
    """Vary the origin, the page boundaries and the words following the opening."""

    programs: ClassVar[dict[str, Path]]
    reverse: Record | None = None

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the original writers and the two independent checks."""
        temp = TemporaryDirectory(dir=directory(pilot=True))
        cls.addClassCleanup(temp.cleanup)
        path = Path(temp.name)
        cls.programs = {
            name: compile_program("returns/" + name, path)
            for name in ("previous", "pairs", "vote", "support/observe")
        }
        for name in ("look", "reopen", "check", "recheck", "reverse"):
            cls.programs[name] = compile_program("returns/shorter/" + name, path)
        cls.programs["literal"] = compile_writer(path)

    def solve(
        self, articles: list[list[str]], prompt: str, future: str = ""
    ) -> tuple[Record | None, Record | None]:
        """Use normal public position indexes for both lookup and voting."""
        temp = TemporaryDirectory(dir=directory(pilot=True))
        self.addCleanup(temp.cleanup)
        path = Path(temp.name)
        base = path / "prose"
        source = base / "train"
        source.mkdir(parents=True)
        target = base / "dev"
        target.mkdir()
        out = base / "returns"
        out.mkdir()

        rows = [line for item in articles for line in item]
        # Ensure the illustrative words can each be distinctive.
        raw = path / "lines"
        raw.write_text(
            "\n".join([*rows, ("the " * 62000).strip()]) + "\n", encoding="utf-8"
        )
        index = path / "links" / "index"
        with redirect_stdout(io.StringIO()):
            build(raw, index)
        names = vocabulary(index)
        pages = [i for i, item in enumerate(articles) for _ in item]
        pages.append(len(articles))
        (source / "pages").write_bytes(array("I", pages).tobytes())
        letters(names, source / "letters")
        encoded([prompt + future], names, target)
        letters(names, target / "letters")

        def run(name: str, *args: str | Path) -> None:
            subprocess.run(
                [self.programs[name], path, *args], check=True, capture_output=True
            )

        run("previous")
        generate(self.programs["literal"], path, "dev", 1)
        for kind in ("one", "three"):
            run("pairs", "dev", kind, out, "1")
            (out / "0").replace(out / f"dev.{kind}.pairs")
        run("vote", "dev", "one", out)
        (out / "all").replace(out / "dev.one.all")
        (out / "all_columns").replace(out / "dev.one.all_columns")
        support = out / "support"
        support.mkdir()
        run("support/observe", "dev", support / "dev.whole", support / "dev.column")
        run("look", "dev", out / "facts")
        run("reverse", "dev", out / "facts", out / "reverse")
        run("reopen", "dev", out / "reopened")
        run("check", "dev", out / "facts", "pilot")
        run("recheck", "dev", out / "reopened", "pilot")
        i = len(prompt.split()) - 1

        def result(key: str, parser: Struct) -> Record | None:
            for row in parser.iter_unpack((out / key).read_bytes()):
                if row[0] == i:
                    return row
            return None

        self.reverse = result("reverse", REVERSE)
        return result("facts", FACTS), result("reopened", REOPENED)

    def test_exclusion(self) -> None:
        """Exclude any article containing the full ending, even its other donors."""
        prompt = "we call white birch today under a clear blue sky"
        articles = [
            [
                "we call hawk today under a clear blue sky home for hawk near us .",
                "we call lion today by each clear blue sky home for lion near us .",
            ],
            [
                "we call elk today on each clear blue sky home for elk near us .",
                "we call brown kite today by every clear blue sky home for brown kite near us .",
            ],
            ["we call elk today by some clear blue sky home for elk near us ."],
            ["we call hawk today by each clear blue sky home for hawk near us ."],
            ["we call fox today by each clear blue sky for fox near us ."],
            ["we today mole call by each clear blue sky home for mole near us ."],
            ["we call fish today by a dark sky home for fish near us ."],
        ]
        result = self.solve(articles, prompt)
        self.assertEqual(result, self.solve(articles, prompt, " before the end ."))
        facts, reopened = result
        if facts is None or reopened is None:
            self.fail("Missing agreement")
        self.assertEqual(facts[2 + 2 * 9], 2)  # E agrees on two articles.
        self.assertGreater(facts[2 + 2 * 9 + 5], 0)  # Two different Zs.
        self.assertEqual(facts[2 + 7 * 9], 1)  # Earlier Y is the same.
        self.assertEqual(facts[2 + 10 * 9], 1)  # Earlier by one.
        self.assertEqual(facts[2 + 11 * 9], 1)  # Reversed flanks.
        self.assertEqual(facts[129 + 2 * 9], 3)  # Shift adds the fish example.

    def test_end(self) -> None:
        """Read a complete Z and stop at the End immediately following it."""
        facts, _ = self.solve(
            [
                ["gull crossed the quiet river gull"],
                ["eel crossed down the quiet river eel"],
                ["crab crossed up the quiet river crab"],
            ],
            "blue whale crossed the quiet river",
        )
        if facts is None:
            self.fail("Missing return")
        self.assertEqual(facts[1:128], facts[128:])
        self.assertEqual(facts[2 + 2 * 9], 2)
        self.assertEqual(facts[2 + 4 * 9], 2)

    def test_shift(self) -> None:
        """The second origin can be made entirely of suggested Masses."""
        facts, _ = self.solve(
            [
                ["they find brass first under from this base we turn to brass"],
                ["we find zinc first somewhere we turn to zinc"],
            ],
            "we find glass first away from this base",
        )
        if facts is None:
            self.fail("Missing shift")
        self.assertFalse(any(facts[1:128]))
        self.assertEqual(facts[129 + 2 * 9], 1)

    def test_new(self) -> None:
        """The shorter ending frees an X inside the longer ending."""
        facts, reopened = self.solve(
            [
                ["we saw blue bird on calm blue sea then came dark clouds"],
                ["we saw hawk on calm blue sea then came hawk again ."],
                ["we saw eagle on calm blue sea then came eagle again ."],
            ],
            "we saw blue bird on calm blue sea",
        )
        self.assertIsNone(facts)
        if reopened is None:
            self.fail("Missing proposal")
        self.assertEqual(reopened[2], 2)
        self.assertEqual(reopened[7], 2)
        self.assertGreater(reopened[12], 0)
        self.assertEqual(reopened[16], 2)

    def test_denominator(self) -> None:
        """Count also articles which keep Y or place something else after D."""
        self.solve(
            [
                [
                    "elders saw iris at dawn beneath the east arch now iris stood aside ."
                ],
                ["others saw birch at noon by the east arch now birch stood aside ."],
                ["others saw larch at night by the east arch now iris stood aside ."],
                ["others saw elm at breakfast by the east arch now local work ."],
                [
                    "others saw pear at noon near the east arch before pear came on stage ."
                ],
            ],
            "some traveller saw cedar at dusk beneath the east arch",
        )
        if self.reverse is None:
            self.fail("Missing reverse check")
        self.assertEqual(self.reverse[1:5], (4, 3, 1, 1))
        self.assertEqual(self.reverse[9:12], (3, 1, 1))
        self.assertEqual(self.reverse[12:16], (3, 3, 1, 1))

    def test_partial(self) -> None:
        """Require the complete Z when the six positions show only its beginning."""
        facts, _ = self.solve(
            [
                [
                    "they call green pine today by an open blue river soon the group will find green pine here"
                ],
                [
                    "they call silver cat today by that open blue river soon the group will find silver cat there"
                ],
                [
                    "they call black crow today at the open blue river soon the group will find black dog here"
                ],
            ],
            "we call red birch today by an open blue river",
        )
        if facts is None:
            self.fail("Missing phrase at offset five")
        self.assertEqual(facts[2 + 2 * 9], 1)
        self.assertEqual(facts[2 + 4 * 9], 0)
