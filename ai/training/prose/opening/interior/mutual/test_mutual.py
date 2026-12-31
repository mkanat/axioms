"""Exercise external article exclusion, exact intersections and partial matches."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from itertools import product
from pathlib import Path

from ai.training.prose.opening.interior import test_transfer as fixture
from ai.training.prose.opening.interior.mutual.audit import direct
from ai.training.prose.opening.interior.mutual.ledger import (
    MISSING,
    RECORD,
    Alignment,
    Literal,
    menus,
)
from ai.training.prose.opening.interior.mutual.run import HERE
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.prose.opening.ledger import WRITTEN, Matrix, Text, numbers
from ai.training.prose.opening.run import compile_cpp


def prepare(root: Path) -> None:
    """Place NEW in a second paragraph of a retained article and OLD outside."""
    fixture.prepare_train(root)
    fixture.prepare_test(root)
    path = root / "links" / "index"
    train = Text(path)
    words = array("I", train.text)
    starts = array("I", train.starts)
    for continuation in (fixture.NEW, fixture.OLD):
        words.extend((9, 7, *fixture.LAST, *continuation, 0))
        starts.append(len(words))
    counts = array("I", [0])
    for i in range(100):
        counts.append(counts[-1] + (words.count(i) if i else 0))
    ids = (i for i, v in enumerate(words) if v)
    posts = array(
        "I",
        sorted(
            ids,
            key=lambda i: (words[i], words[i - 1], words[i - 2] if words[i - 1] else 0),
        ),
    )
    for name, column in (
        ("text", words),
        ("starts", starts),
        ("counts", counts),
        ("positions", posts),
    ):
        (path / name).write_bytes(column)
    (root / "prose" / "train" / "pages").write_bytes(array("I", [7, 8, 9, 9, 10]))
    (root / "train.letters").write_bytes(bytes([1]) * 100)
    literal = root / "prose" / "literal" / "dev.one"
    records = array("I", numbers(literal))
    at = 8 * fixture.Q
    origin = Matrix(root).site(0).cut + starts[0] - 1
    records[at : at + 8] = array("I", [3, 5, 4, origin, 1, origin, 1, 1])
    literal.write_bytes(records)


def examples(root: Path) -> list[tuple[int, ...]]:
    """Write many complete small sets for comparison with direct set intersections."""
    sequences = [
        pad(x)
        for x in (
            (0,),
            (1, 0),
            (2, 3, 3, 0),
            (3, 2, 3, 0),
            (3, 3, 2, 0),
            (9, 2, 3, 4, 5, 6),
        )
    ]
    expected: list[tuple[int, ...]] = []
    with (root / "offers").open("wb") as raw, (root / "old").open("wb") as before:
        for i, (x, y, z, out) in enumerate(
            product(sequences, sequences, sequences, (0, 1, 2))
        ):
            if x == y:
                continue
            a = [
                Literal(1, 7 if out else MISSING, x),
                Literal(2, 6 if out > 1 else MISSING, y),
            ]
            g = [Alignment(11, (3, 1, 0), 11, 1, z), Alignment(12, (3, 1, 0), 14, 2, y)]
            table = array("I", [i, 0, 12, len(a), len(g), out, 5, 4])
            for item in a:
                table.extend((item.first, item.outside, *item.words))
            for r in g:
                table.extend((r.first, *r.score, r.best, r.count, *r.words))
            table.tofile(raw)
            before.write(WRITTEN.pack(i, *y))
            v = direct(a, g)
            expected.append((*v[:4], *v.labels))
    return expected


class Tests(unittest.TestCase):
    """Use independent real layouts for the source paragraphs and both candidate sets."""

    def test_compare(self) -> None:
        """Cover empty outside sets, identical surfaces, End and repeated words."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            expected = examples(p)
            choices = p / "choices"
            exe = compile_cpp(HERE / "combine.cpp", p)
            subprocess.run(
                [exe, p / "offers", p / "old", choices, p / "new"],
                check=True,
                capture_output=True,
            )
            actual = [x[8:] for x in RECORD.iter_unpack(choices.read_bytes())]
            self.assertEqual(actual, expected)

    def test_reuse(self) -> None:
        """An additional paragraph of a retained article cannot count as outside."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            prepare(p)
            transfer = compile_cpp(HERE.parent / "transfer.cpp", p)
            subprocess.run(
                [transfer, p, "dev", p, p / "dev"], check=True, capture_output=True
            )
            collect = compile_cpp(HERE / "collect.cpp", p)
            combine = compile_cpp(HERE / "combine.cpp", p)
            build = [collect, p, "dev", p, p, p / "offers"]
            subprocess.run(build, check=True, capture_output=True)
            (m,) = menus(p / "offers")
            self.assertEqual((m.h.a, m.h.g, m.h.d), (5, 3, 1))
            self.assertEqual(m.literal(3).words, fixture.NEW)
            self.assertEqual(m.literal(3).outside, MISSING)
            self.assertEqual(m.literal(4).words, fixture.OLD)
            self.assertEqual(m.literal(4).outside, m.literal(4).first)
            subprocess.run(
                [combine, p / "offers", p / "dev.tie", p / "choices", p / "new"],
                check=True,
                capture_output=True,
            )
            (raw,) = RECORD.iter_unpack((p / "choices").read_bytes())
            self.assertEqual(m.words(raw[12 + 2]), fixture.NEW)
            self.assertEqual(m.words(raw[12 + 4]), fixture.OLD)
            self.assertEqual(m.words(raw[12 + 6]), fixture.NEW)
            expected = (p / "offers").read_bytes()
            target = p / "prose" / "dev" / "text"
            target.write_bytes(array("I", [0, 0, *fixture.QUERY, *fixture.OLD, 0]))
            subprocess.run(build, check=True, capture_output=True)
            self.assertEqual((p / "offers").read_bytes(), expected)
            literal = p / "prose" / "literal" / "dev.one"
            records = array("I", numbers(literal))
            records[8 * fixture.Q + 1] -= 1
            literal.write_bytes(records)
            bad = subprocess.run(build, check=False, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"Different literal count", bad.stderr)


if __name__ == "__main__":
    unittest.main()
