# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise discovery, all positions, writing, abstention and novelty on small rows."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.recurrence.demo import one, request
from ai.training.recurrence.ledger import Trial, Vote, numbers, records
from ai.training.recurrence.measure import Score, has
from ai.training.recurrence.novel import locate
from ai.training.recurrence.openings import Vocab, eligible, read_frames, write
from ai.training.recurrence.placement import Return, exchanged
from ai.training.recurrence.policy import alternatives, use
from ai.training.recurrence.survey import compile_program, prepare

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Record
    from ai.training.recurrence.openings import Frame

TOWN = "is a place in green land . it is"
SOURCE = [
    f"{x} {TOWN} the seat of {x} district ." for x in ("Alpha", "Beta Creek", "Gamma")
] + [
    f"Delta {TOWN} a different province .",
    "Alpha is a place in blue land . it is quite different .",
    "Alpha is a place in blue land . it is the seat of Alpha district .",
    "Q was over all the rest Q Q Q and Q .",
    "S was over all the rest S S S .",
    "T was over all the rest T .",
    "U was over all the rest",
    "V was over all the rest a little more",
    "First saw them far away today First saw them",
    "Second saw them far away today Second saw them",
    "First saw them far away today First saw them again",
]
FORMS = [f"{x} {TOWN}" for x in ("Indigo", "New Hope", "Blue Sky Heights")]


class Pipeline(unittest.TestCase):
    """Use real position indices and C++ tables on a fixed independent fixture."""

    output: ClassVar[Path]
    data: ClassVar[Index]
    vocab: ClassVar[Vocab]
    frames: ClassVar[dict[Frame, int]]
    replies: ClassVar[list[Record]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the tables in an isolated folder once."""
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        root = Path(temporary.name)
        base = root / "index"
        cls.output = root / "scan"
        text = root / "train.txt"
        text.write_text("".join(s + "\n" for s in SOURCE), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            build(text, base)
        cls.data = Index(base)
        prepare(base, cls.output)
        for name in ("survey", "align"):
            subprocess.run(
                [compile_program(name, root), base, cls.output],
                capture_output=True,
                check=True,
            )
        cls.frames = read_frames(cls.output / "frames")
        cls.vocab = Vocab(base)
        with redirect_stdout(io.StringIO()):
            write(FORMS, cls.vocab, cls.frames, cls.output, "demo")
        subprocess.run(
            [compile_program("write", root), base, cls.output, "demo"],
            capture_output=True,
            check=True,
        )
        cls.replies = list(records(cls.output / "demo.tsv"))

    def last(self, i: int) -> Record:
        """Locate the forecast following the complete visible row."""
        return next(
            r
            for r in self.replies
            if (int(r["row"]), int(r["cut"])) == (i, len(FORMS[i].split()))
        )

    def test_width(self) -> None:
        """Both expansion and contraction preserve the far side of X."""
        for i, x in enumerate(("Indigo", "New Hope", "Blue Sky Heights")):
            r = self.last(i)
            self.assertEqual(int(r["w"]), i + 1)
            self.assertEqual(Vote(*numbers(r["move_vote"])).step, 3)
            self.assertEqual(
                numbers(r["move"]),
                tuple(self.vocab.encode(f"the seat of {x} district .")[:6]),
            )
            self.assertEqual(
                numbers(r["literal"]),
                tuple(self.vocab.encode("the seat of alpha district .")),
            )
            self.assertEqual(int(r["repeats"]), 3)
            self.assertEqual(int(r["sites"]), 4)
            self.assertEqual(int(r["base_sites"]), 6)
            self.assertEqual(int(r["b"]) + int(r["c"]), len(TOWN.split()))
            self.assertEqual(int(r["b"]), 2)
            self.assertEqual(r["move"], r["step"])

    def test_intervention(self) -> None:
        """Changing the moved origin leaves the rest of the continuation alone."""
        p = tuple(self.vocab.encode(FORMS[1]))
        r = self.last(1)
        reply = one(r, {"whole": "1 2 3"})
        t = Trial(
            0,
            len(p),
            p,
            (),
            clear=True,
            data=r,
            fixed={},
            replies={"move": reply.result},
        )
        self.assertEqual(
            t.replace("move", 1), reply.result[:3] + p[1:3] + reply.result[5:]
        )
        bad = t._replace(visible=p[::-1])
        with self.assertRaises(ValueError):
            bad.replace("move", 1)

    def test_prefix_independence(self) -> None:
        """Additional invisible words cannot change frame eligibility at a cut."""
        line = self.vocab.encode(FORMS[1])
        after = line + self.vocab.encode("new hope springs sharply away")
        before = list(eligible(self.vocab, self.frames, line))
        self.assertEqual(
            before,
            [
                (q, h)
                for q, h in eligible(self.vocab, self.frames, after)
                if q <= len(line)
            ],
        )
        filename = self.output / "shorter.requests"
        self.assertEqual(request(self.vocab, self.frames, [line, []], filename), 1)
        self.assertEqual(
            numbers(filename.read_text(encoding="utf-8"))[2 : 2 + len(line)],
            tuple(line),
        )

    def test_occurrences(self) -> None:
        """Count a return only once per position, even with several possible offsets."""
        raw = (self.output / "sites").read_bytes()
        site = Struct("=4I")
        found = list(site.iter_unpack(raw))
        self.assertEqual([p for p in found if p[:3] == (6, 6, 1)], [(6, 6, 1, 0)])
        self.assertIn((9, 6, 1, 6), found)
        self.assertEqual(len({p[:3] for p in found}), len(found))

    def test_distinct(self) -> None:
        """Three identical frames with only two opening values cannot qualify."""
        line = self.vocab.encode("Unseen saw them far away today")
        self.assertEqual(list(eligible(self.vocab, self.frames, line)), [])

    def test_novelty(self) -> None:
        """One and two words in mid-row count as observed. Do not cross End."""

        def probe(words: str) -> tuple[int, int]:
            return locate(self.data, self.vocab, tuple(self.vocab.encode(words)), 0)

        self.assertNotEqual(probe("different")[0], -1)
        self.assertEqual(probe("different province"), (3, 11))
        self.assertEqual(probe("a different province ."), (3, 10))
        self.assertEqual(probe("province . alpha"), (-1, -1))
        self.assertEqual(probe("indigo"), (-1, -1))


class Policies(unittest.TestCase):
    """Check switch rules without using any language observations."""

    def test_select(self) -> None:
        """Require X and two sites, even for a tied continuation."""
        self.assertFalse(use(Vote(100, 0, 8, 6)))
        self.assertFalse(use(Vote(1, 0, 8, 3)))
        v = Vote(2, 1, 8, 5)
        self.assertTrue(use(v))
        a = alternatives(v, (7,), (8,), 5, (3, 8))
        self.assertEqual(a["prefer"], (7,))
        self.assertEqual(a["untied"], (8,))
        self.assertEqual(a["share"], (7,))
        self.assertEqual(a["majority"], (8,))
        self.assertEqual(one(None, {"whole": ""}).result, ())

    def test_exchange(self) -> None:
        """Keep the width and exclude the same page at every alternative placement."""
        a = Return(0, 2, 1, (1, 2))
        b = Return(0, 2, 2, (1,))
        c = Return(1, 2, 1, (1,))
        d = Return(2, 2, 3, ())
        self.assertAlmostEqual(exchanged([a, b, c, d]), 0.5 + 0.5 + 1 / 3)
        with self.assertRaises(ValueError):
            exchanged([a, b])
        with self.assertRaises(ValueError):
            exchanged([a, c, d._replace(width=3)])
        with self.assertRaises(ValueError):
            exchanged([a, c, d._replace(step=5)])

    def test_hit(self) -> None:
        """Exclude an early End from real horizons and pair changes by page."""
        s = Score()
        real = (1, 2, 3, 4, 5, 6)
        s.add(0, 1, (2, 0), (2, 0), (0,))
        s.add(1, 6, real, real, ())
        s.add(1, 6, real, (1, 2, 0), real)
        self.assertEqual(s.counts(), (3, 2, 1, 1, 2, 2, 1, 1, 0, 0))
        self.assertTrue(has(real, (4, 5, 6)))
        self.assertFalse(has(real, (5, 6, 1)))
