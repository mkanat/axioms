"""Change one distant Mass while holding the intended exchange fixed."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion]
import unittest
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.write.reference import Question, Row
from ai.training.editions.unpaired.write.resume.read import (
    Example,
    Origin,
    Self,
    conditions,
)
from ai.training.editions.unpaired.write.resume.report import paired, pooled
from ai.training.editions.unpaired.write.resume.run import run
from ai.training.editions.unpaired.write.resume.score import (
    Attempt,
    Counts,
    aggregate,
    groups,
    score,
)
from ai.training.editions.unpaired.write.run import Job, compile_program, write
from ai.training.editions.unpaired.write.test_write import work
from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator


def examples() -> Iterator[tuple[str, str]]:
    """Cross near/far, whole/partial exchange and to/with."""
    bridges = ("", "read the long letter from the school board before we ")
    for way, bridge, word in product(("", "slowly back "), bridges, ("to", "with")):
        x = f"we will walk {way}home and {bridge}talk {word} max before noon ."
        yield x, x.replace("home", "to our house")
    yield "we stayed .", "we stayed ."


def fixtures(root: Path) -> Job:
    """Provide two witnesses for expanding home into three positions."""
    job = Job("x-y", root, root / "resume", ("unit",))
    job.train("unit").parent.mkdir()
    job.train("unit").write_text(
        "we hurried home soon .\twe hurried to our house soon .\n"
        "we walked home together .\twe walked to our house together .\n",
        encoding="utf-8",
    )
    prompts = []
    with (root / "evaluation.tsv").open("w", encoding="utf-8") as answers:
        for i, (x, y) in enumerate(examples()):
            print(i, "book", 1, i + 1, x, y, sep="\t", file=answers)
            for k in range(len(y.split()) + 1):
                prompts.append((k, x, y.split()[:k], i, int(k + 6 <= len(y.split()))))
    with (
        job.requests.open("w", encoding="utf-8") as requests,
        (root / "positions.tsv").open("w", encoding="utf-8") as positions,
    ):
        for k, source, prefix, i, novel in sorted(prompts):
            print(source, " ".join(prefix), sep="\t", file=requests)
            print(i, k, 1, novel, sep="\t", file=positions)
    return job


class TestReplay(unittest.TestCase):
    """Test the mechanism and the reporting controls on a known example."""

    def test_intervention(self) -> None:
        """Only a second occurrence of to sends the origin past our first exchange."""
        with work() as tmp:
            job = fixtures(Path(tmp))
            exe = compile_program(job.out.parent)
            write(exe, job.train("unit"), job.requests, job.out.parent / "unit.tsv")
            run(job)
            rows = conditions(job)["unit"]
            table = aggregate(job)
            score(job)
            sums = [
                (cell, totals) for cell, totals in pooled(job) if cell.panel == "far"
            ]
            restored = sum(
                c["hide_only"]
                for (direction, _, panel), c in paired(job)
                if panel == "far" and direction == "all"
            )
        self.assertEqual(len(sums), 16)
        self.assertEqual(restored, 2)
        self.assertEqual(len(rows), 8)
        for result in rows.values():
            q = result.question.row
            o = result.own
            self.assertEqual(o.full, (*q.y, END))
            self.assertEqual(o.kept, o.pinned)
            self.assertEqual(o.reset, result.given)
            self.assertEqual(o.reset, o.literal)
            if "to" in q.x:
                self.assertNotEqual(o.kept, o.reset)
                self.assertNotEqual(o.kept, o.delay)
                self.assertGreater(o.origin.reset_x, o.origin.x)
                if "letter" in q.x:
                    self.assertEqual(o.hide, o.kept)
                    self.assertEqual(o.neighbor, o.reset)
                else:
                    self.assertFalse(o.hide)
                if "slowly" in q.x:
                    self.assertEqual(o.reset, ("max", "before", "noon", ".", END))
                    self.assertEqual(o.delay[:2], ("our", "house"))
            else:
                self.assertEqual(o.kept, o.reset)
                self.assertEqual(o.kept, o.delay)
        hidden = table[("book", "unit", "far", "hide")]
        neighbor = table[("book", "unit", "far", "neighbor")]
        self.assertEqual((hidden.n, hidden.restored, neighbor.restored), (2, 2, 0))
        reset = table[("book", "unit", "eligible", "reset")]
        self.assertEqual((reset.n, reset.same, reset.whole_loss), (8, 4, 4))
        for panel in ("inside", "boundary"):
            group = table[("book", "unit", panel, "reset")]
            self.assertEqual((group.n, group.six_loss, group.end_loss), (4, 2, 2))

    def test_visible_part(self) -> None:
        """Seeing one's own first word can eliminate a deeper tie at the same origin."""
        with work() as tmp:
            job = Job("x-y", Path(tmp), Path(tmp) / "resume", ("competing",))
            path = job.train("competing")
            path.parent.mkdir()
            path.write_text(
                "we went back home and sang .\twe went back to the station and sang .\n"
                "they headed back home and ate .\tthey headed back to the station and ate .\n"
                "we came back home and rested .\twe came back inside and rested .\n"
                "he went back home and smiled .\the went back inside and smiled .\n"
                "we went back home before dusk .\twe went back to our house before dusk .\n"
                "we rushed back home on sunday .\twe rushed back to our house on sunday .\n"
                "we hurried back home at midnight .\twe hurried back to our house at midnight .\n",
                encoding="utf-8",
            )
            job.requests.write_text(
                "we will walk slowly back home and talk with max before noon .\t\n"
                "we will walk slowly back home then talk with max before noon .\t\n",
                encoding="utf-8",
            )
            run(job)
            lines = job.ledger("competing").read_text(encoding="utf-8").splitlines()
        before_and, before_then = map(Self.read, lines[1:])
        for item in (before_and, before_then):
            self.assertEqual(item.kept[:2], ("our", "house"))
            self.assertEqual(item.kept, item.delay)
            self.assertEqual(item.pinned, item.reset)
            self.assertEqual(item.origin.reset_x, item.origin.x)
            self.assertEqual(item.origin.reset_y, item.origin.y)
        self.assertEqual(before_and.pinned[:2], ("the", "station"))
        self.assertEqual(before_then.kept, before_then.pinned)

    def test_early(self) -> None:
        """Too few generated words count as failures for the all-row comparison."""
        outcome = Self.read(
            "\t".join([*(["-1"] * 10), "stopped [End]", "", "", "", "", "", ""])
        )
        y = ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l")
        e = Example(
            Question(Row("book", y, y), 6, clear=True, novel=True),
            outcome,
            (*y[6:], END),
        )
        self.assertEqual(list(groups(e, {()})), ["eligible"])
        given = Counts()
        given.add(e, Attempt(y[:6], e.given))
        self.assertEqual((given.n, given.ready, given.same), (1, 0, 0))
        self.assertEqual((given.six_gain, given.end_gain, given.whole_gain), (1, 1, 1))

    def test_wrong_prefix(self) -> None:
        """Correct endings can follow different openings."""
        y = ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l")
        x = ("other", *y[1:])
        origin = Origin(6, 6, 1, 1, 6, 6, 6, 6, 6, 6)
        rest = (*y[6:], END)
        outcome = Self(origin, (*x, END), rest, rest, rest, rest)
        e = Example(
            Question(Row("book", x, y), 6, clear=True, novel=True), outcome, rest
        )
        self.assertIn("missed", set(groups(e, {x[:6]})))
        kept, given = Counts(), Counts()
        kept.add(e, Attempt(x[:6], rest))
        given.add(e, Attempt(y[:6], rest))
        self.assertEqual((kept.end, kept.whole), (1, 0))
        self.assertEqual((given.end, given.whole, given.whole_gain), (1, 1, 1))
