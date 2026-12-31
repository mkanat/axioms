"""Interventions on word assignments, transferred continuations and literal ties."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import csv
import struct
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from ai.training.simple.mobility.transfer import (
    alternate,
    construct,
    counts,
    demo,
    run,
    score,
    signed,
    within,
)

EXCHANGES = """\
mound\thill\t1\t3
stream\triver\t3\t3
flower\trose\t2\t3
lawn\tgarden\t1\t3
ranch\tfarm\t2\t3
"""
ORDINARY = """\
amber mound winds twice .
yellow mound winds twice .
gray mound winds once .
blue stream moves briefly .
green stream moves .
the small flower opens in may .
the small flower opens in may .
winds winds winds winds winds winds winds winds moves moves moves moves moves moves moves moves
beige stone opens .
mound stone opens .
stream stone opens .
lawn shines
ranch feeds
shines shines shines shines shines shines shines shines feeds feeds feeds feeds feeds feeds feeds feeds
"""
SIMPLE = """\
see hill
hill in town
town rises
beside river
a river near sea
rose sits
rose opens

an empty yard
by the water
on the hill
an old garden
our farm
clouds
"""
EXAMPLES = """\
hill winds
river moves
rose
the small rose opens in may .
hill winds
river moves
winds hill
moves river
beige rose opens
hill rose opens
river rose opens
"""


def fixture(root: Path) -> None:
    """Create a disjoint toy vocabulary with two offered words in the same count band."""
    table = root / "mobility"
    for name in (
        "exchanges.tsv",
        "weak.tsv",
        "skip1/exchanges.tsv",
        "swapped/exchanges.tsv",
        "strong/initial-strict.tsv",
        "strong/final-strict.tsv",
    ):
        target = table / name
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(EXCHANGES, encoding="utf-8")
    (table / "witnesses.tsv").write_text(
        "mound\thill\t0\t1\t1\t1\nstream\triver\t3\t1\t1\t3\nstream\triver\t4\t1\t1\t3\n",
        encoding="utf-8",
    )
    (root / "train.en.txt").write_text(ORDINARY, encoding="utf-8")
    (root / "train.simple.txt").write_text(SIMPLE, encoding="utf-8")
    (root / "calibrate.simple.txt").write_text(EXAMPLES, encoding="utf-8")
    (root / "within.simple.txt").write_text(
        "hill winds then river moves\ngarden shines then farm feeds\nwinds hill and moves river\n",
        encoding="utf-8",
    )
    (root / "clean").write_text("\n".join(map(str, range(11))) + "\n", encoding="utf-8")


def find(folder: Path, table: str, **filters: str) -> dict[str, str]:
    """Read a single row selected by its full condition names."""
    with (folder / f"{table}.tsv").open(encoding="utf-8") as f:
        rows = [
            row
            for row in csv.DictReader(f, delimiter="\t")
            if all(row[k] == v for k, v in filters.items())
        ]
    if len(rows) != 1:
        raise ValueError(f"Expected one row of {table} for {filters}, got {len(rows)}")
    return rows[0]


class SignedTests(unittest.TestCase):
    """Exercise the full pipeline with only one target edition."""

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Once per class create the two covered training texts and unpaired examples."""
        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        root = Path(temporary.name)
        fixture(root)
        dest = root / "indexed"
        run.setup(root, dest)
        run.prepare_pairs(root, dest)
        signed.stronger(root / "mobility", dest)
        cls.folder = dest / "calibrate.simple"
        cls.other = dest / "within.simple"
        run.make_openings(root, dest, "simple", "calibrate", cls.folder)
        run.make_openings(root, dest, "simple", "within", cls.other)
        run.issue(run.compile_tool(dest, "writer"), dest, cls.folder, "simple")
        score.score(
            run.compile_tool(dest, "score"), dest, cls.folder, "simple", root / "clean"
        )
        signed.issue(
            run.compile_tool(dest, "questions"),
            run.compile_tool(dest, "assign"),
            dest,
            cls.folder,
            "simple",
        )
        signed.tally(run.compile_tool(dest, "tally"), dest, cls.folder, "simple")
        alternate.joint(run.compile_tool(dest, "joint"), cls.folder)
        alternate.refine(
            run.compile_tool(dest, "refine"),
            run.compile_tool(dest, "compare"),
            dest,
            cls.folder,
            "simple",
        )
        construct.run(
            run.compile_tool(dest, "construct"),
            run.compile_tool(dest, "readback"),
            dest,
            cls.folder,
            "simple",
        )

        run.compile_tool(dest, "within")
        counts.evaluate(run.compile_tool(dest, "counts"), dest, cls.folder, "simple")

    def test_counts(self) -> None:
        """Distinguish a common Mass from a word that follows a specific terminal."""
        seen = list(within.read(self.folder / "counts", 10))
        self.assertTrue(any(v[4] != v[5] for v in seen))
        after = find(
            self.folder, "counts", subset="eligible", method="after", base="literal"
        )
        previous = find(
            self.folder, "refine", subset="all", method="after_Y", base="literal"
        )
        for field in ("gain", "loss", "changed"):
            self.assertEqual(after[field], previous[field])

    def test_manual_prompt(self) -> None:
        """Return exactly the saved third-round answer on a prefix with a hidden suffix."""
        root = self.folder.parent
        trial = demo.continuation(root, "simple", "river rose")
        with (self.folder / "construction_cases.tsv").open(encoding="utf-8") as stream:
            questions = csv.DictReader(stream, delimiter="\t")
            recorded = next(
                r
                for q, r in zip(
                    questions, within.read(self.folder / "constructed", 90), strict=True
                )
                if q["page"] == "10" and q["cut"] == "2"
            )
        names = demo.words(root)
        self.assertEqual(trial.original["literal"], demo.decode(names, recorded[6:12]))
        self.assertEqual(
            trial.constructed["third"], demo.decode(names, recorded[60:66])
        )
        self.assertEqual(trial.constructed["third"][0], "opens")
        self.assertEqual(
            demo.continuation(root, "simple", "unknown").original["literal"], ()
        )

    def test_manual_assignment(self) -> None:
        """Keep assignment results when the two explicitly offered words exchange order."""
        root = self.folder.parent
        direct = demo.choice(root, "simple", 1, ("hill", "river", "winds", "moves"))
        swapped = demo.choice(root, "simple", 1, ("hill", "river", "moves", "winds"))
        self.assertEqual(direct.joint, 1)
        self.assertEqual(swapped.joint, -1)
        self.assertEqual(direct.decisions["reverse"], 0)
        self.assertEqual(
            {k: -v for k, v in direct.decisions.items()}, swapped.decisions
        )

    def test_competitors(self) -> None:
        """Preserve four observed placements while exchanging their alternatives."""
        within.check_decoder(self.folder)
        directory = self.other / "within"
        directory.mkdir(exist_ok=True)
        root = self.other.parent
        subprocess.run(
            [root / "within", root, self.other / "given", "simple", directory],
            check=True,
        )
        subprocess.run(
            [
                root / "assign",
                root,
                directory / "questions",
                "simple",
                directory / "choices",
            ],
            check=True,
        )
        results = within.score(self.other)
        for group in ("within", "matched", "cross"):
            value = results[(1, group, "third")]
            self.assertEqual(value.n, 2)
            self.assertEqual(value.win, 2)
        self.assertEqual(results[(-1, "within", "third")].n, 1)
        self.assertEqual(results[(-1, "matched", "third")].n, 0)

    def test_construction(self) -> None:
        """Corroborate a word at +2 using an origin, or an exchange discovered later."""
        with (self.folder / "construction_cases.tsv").open(encoding="utf-8") as stream:
            examples = {
                int(r["page"]): r
                for r in csv.DictReader(stream, delimiter="\t")
                if r["cut"] == "2"
            }
        self.assertEqual(examples[8]["columns_minus_terminal"], "1")
        self.assertEqual(examples[9]["third_minus_columns"], "1")
        self.assertEqual(examples[9]["third_minus_first"], "0")
        self.assertEqual(examples[10]["third_minus_first"], "1")
        copied = find(
            self.folder,
            "construction",
            subset="eligible",
            method="literal",
            base="literal",
        )
        self.assertEqual(copied["new_six"], "0")

    def test_distinct_assignments(self) -> None:
        """Duplicate uses collapse into the earliest question. Boundaries do not leak."""
        choices = list(
            struct.iter_unpack("<9I", (self.folder / "questions").read_bytes())
        )
        self.assertEqual([row[-1] for row in choices], [0, 4])
        answers = list(
            struct.iter_unpack("<3I", (self.folder / "solutions").read_bytes())
        )
        self.assertEqual(sorted(answers[0][:2]), [1, 4])
        self.assertEqual(len(answers), 2)

    def test_transferred_placements(self) -> None:
        """The assigned pair wins at +1 and ties with the sign reversed."""
        for method in ("first", "third", "outside", "unpaired"):
            result = find(
                self.folder, "positions", subset="all", offset="1", method=method
            )
            self.assertEqual(
                (result["win"], result["tie"], result["loss"]), ("1", "0", "0")
            )
        for method in ("reverse", "Y_any", "farther"):
            result = find(
                self.folder, "positions", subset="all", offset="1", method=method
            )
            self.assertEqual(result["tie"], "1")
        move = find(
            self.folder,
            "transitions",
            subset="all",
            offset="1",
            before="Y_any",
            after="third",
        )
        self.assertEqual(move["tw"], "1")
        result = find(
            self.folder,
            "joint",
            subset="none_Y",
            offset="1",
            method="third",
            order="Y_then_X",
        )
        self.assertEqual(result["improved"], "1")

    def test_witnesses(self) -> None:
        """Both donors for one alternative were discovery pages. Only one independent spelling survived."""
        first = next(struct.iter_unpack("<6I", (self.folder / "choices").read_bytes()))
        flags = first[:4]
        self.assertEqual(sum(bool(f & 1) for f in flags), 1)
        self.assertEqual(sum(bool(f & 4) for f in flags), 2)
        self.assertEqual(sum(bool(f & (1 << 16)) for f in flags), 1)
        self.assertEqual(sum(bool(f & (1 << 17)) for f in flags), 1)

    def test_literal_ties(self) -> None:
        """A second-round partner resolves the two observed words after rose."""
        changed = find(
            self.folder,
            "refine",
            subset="eligible_tie",
            method="order_third",
            base="order_first",
        )
        self.assertGreater(int(changed["changed"]), 0)
        restored = find(
            self.folder, "refine", subset="all", method="r2_third", base="literal"
        )
        original = find(
            self.folder, "writer", subset="all", method="two_after", base="literal"
        )
        self.assertEqual(restored["changed"], original["changed"])
        self.assertEqual(restored["gain"], original["gain"])


if __name__ == "__main__":
    unittest.main()
