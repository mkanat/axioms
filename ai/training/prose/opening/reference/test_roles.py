# ruff: file-ignore[pytest-unittest-assertion]
"""Compare role matching and writing with independently enumerated alternatives."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import build
from ai.training.corpus.links.lookup import Link
from ai.training.prose.opening.reference.assess import observations, panels, roles
from ai.training.prose.opening.reference.audit import Check
from ai.training.prose.opening.reference.counts import Change, Group, Label
from ai.training.prose.opening.reference.events import WORK
from ai.training.prose.opening.reference.questions import (
    Three,
    Use,
    Verified,
    question,
    rare,
    unlabelled,
)
from ai.training.prose.opening.reference.run import CODE, VIEWS
from ai.training.prose.opening.run import compile_cpp
from ai.training.prose.prepare import encoded, letters, vocabulary


class Units(unittest.TestCase):
    """Check repeated displays, distinct paragraph counting and paired summaries."""

    def test_select(self) -> None:
        """Unknown Masses qualify while counts at exactly the threshold do not."""
        keep = rare(bytes([0, 1, 1, 1]), [0, 0, 100000, 199999])
        self.assertEqual(keep, bytes([0, 0, 1, 1]))
        data = ((1, 2, 2, 3), (3, 1, 2), (1, 2), (2, 3), (3, 3))
        items = list(unlabelled(range(len(data)), data.__getitem__, keep))
        self.assertEqual(
            items,
            [
                Three(Use(0, 1), Use(1, 2), Use(2, 1)),
                Three(Use(0, 3), Use(1, 0), Use(3, 1)),
            ],
        )

    def test_label(self) -> None:
        """A longer label can change even when the destination is the same."""
        data = ((1, 2, 3), (2, 3), (4, 2, 3))
        a = Verified(Use(0, 1), Link(0, 0, 2, 4, 0, 2, 0), 7)
        b = Verified(Use(1, 0), Link(1, 0, 1, 6, 0, 1, 0), 5)
        c = Verified(Use(2, 1), Link(2, 0, 2, 6, 0, 3, 0), 5)
        x = question(data.__getitem__, a, b, c)
        self.assertEqual(x.widths, (2, 1, 2))
        self.assertEqual(x.truth, 1)
        self.assertFalse(x.shared)

    def test_changes(self) -> None:
        """Opposing gains and losses on one page cancel before counting pages."""
        s = Change()
        a = (1, 2, 3, 4, 5, 6)
        b = (2, 3, 4, 5, 6, 7)
        s.add(6, a, a, b)
        s.add(6, b, a, b)
        s.add(8, (0,), (), (0,))
        self.assertEqual(s.counts(), (1, 1, 1, 3, 1, 2, 0, 1, 2, 1, 1, 0, 0))

    def test_classes(self) -> None:
        """Check class-conditional assignment scores and the filled tie convention."""
        g = Group()
        g.assign(1, Label(1, 1, 1, 1, 0), {"run": -1, "signed": 0})
        g.assign(1, Label(1, 1, 1, 1, 1), {"run": 0, "signed": 1})
        g.assign(2, Label(0, 1, 1, 1, 0), {"run": -1, "signed": 1})
        self.assertEqual(
            g.editorial["signed"].row(), (3, 2, 0, 1, 0, 0, 1, 1, 3, 1, 1, 1)
        )


class Direct(unittest.TestCase):
    """Use a full tiny index, including page repeats and a zero-evidence query."""

    programs: ClassVar[dict[str, Path]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build both C++ paths once."""
        t = TemporaryDirectory(dir=WORK if WORK.is_dir() else None)
        cls.addClassCleanup(t.cleanup)
        cls.programs = {
            n: compile_cpp(CODE / f"{n}.cpp", Path(t.name))
            for n in ("occupants", "decide")
        }

    @staticmethod
    def fixture(root: Path, last: str) -> Path:
        """Create same and different alternative sets around three query Masses."""
        train = root / "prose" / "train"
        target = root / "prose" / "dev"
        folder = root / "roles"
        for p in (train, target, folder):
            p.mkdir(exist_ok=True, parents=True)
        source = root / "source"
        index = root / "links" / "index"
        base = (
            "red fox tail",
            "pink fox nose",
            "blue bear fur",
            "red other tail",
            "item red item",
            "early , fox",
            "pink . fox",
            "blue ! bear",
        )
        lines = (*base, *base, *base, "pink wolf", "pink wolf", "pink wolf")
        pages = [i // len(base) for i in range(len(lines))]
        source.write_text("\n".join(lines) + "\n", encoding="ascii")
        with redirect_stdout(io.StringIO()):
            build(source, index)
        ids = vocabulary(index)
        letters(ids, train / "letters")
        (train / "pages").write_bytes(array("I", pages).tobytes())
        cases = [
            "red item tail",
            "blue item fur",
            f"pink item {last}",
            "early , lost",
            "blue ! lost",
            f"pink . lost {last}",
            "x",
            "x",
            f"x {last}",
            "red red item",
            "red blue item",
            f"red pink item {last}",
        ]
        encoded(cases, ids, target)
        for name in ("plain", "linked"):
            (folder / name).write_text(
                "0 1 1 1 2 1\n3 2 4 2 5 2\n6 0 7 0 8 0\n9 2 10 2 11 2\n",
                encoding="ascii",
            )
        (folder / "labels").write_text("0 1 1 1 1\n" * 4, encoding="ascii")
        return folder

    def pipeline(self, last: str) -> dict[str, bytes]:
        """Regenerate all requested columns even after altering the hidden ending."""
        t = TemporaryDirectory(dir=WORK if WORK.is_dir() else None)
        self.addCleanup(t.cleanup)
        root = Path(t.name)
        folder = self.fixture(root, last)
        args = [root, "dev", folder]
        subprocess.run(
            [self.programs["occupants"], *args, folder], check=True, capture_output=True
        )
        check = Check(root, folder, "dev")
        n, _ = check.verify(size=10000)
        self.assertEqual(n, len(check.cells))
        out = {}
        for name in VIEWS:
            path = folder / f"{name}.answers"
            subprocess.run(
                [self.programs["decide"], *args, name, path],
                check=True,
                capture_output=True,
            )
            self.assertEqual(check.sample(name), 4)
            out[name] = path.read_bytes()
        first, second, empty, _ = observations(folder, "plain")
        d = first[1]
        self.assertEqual((d["signed_a"], d["signed_b"], d["signed_c"]), (2, 1, 1))
        self.assertEqual((d["signed_ac"], d["signed_bc"]), (1, 0))
        self.assertEqual(d["once_c"], 2)
        self.assertEqual((roles(d)["run"], roles(d)["run_signed"]), (0, -1))
        self.assertIn("different_and_disjoint", set(panels(d, None)))
        self.assertEqual(second[1]["far"], -1)
        self.assertEqual(empty[1]["signed"], 0)
        self.assertEqual(out["plain"], out["linked"])
        return out

    def test_hidden(self) -> None:
        """The complete view can change while both prefix views remain identical."""
        first = self.pipeline("tail")
        second = self.pipeline("fur extra words")
        self.assertEqual(first["plain"], second["plain"])
        self.assertEqual(first["linked"], second["linked"])
        self.assertNotEqual(first["both"], second["both"])
