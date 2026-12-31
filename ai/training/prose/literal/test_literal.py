# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test every opening from raw training rows against a separate direct scan."""

from __future__ import annotations

import io
import tempfile
import unittest
from array import array
from contextlib import redirect_stdout
from itertools import chain, product
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.completion.index import build
from ai.training.prose.literal.audit import RECORD, SILENT, Direct, Reply, run
from ai.training.prose.literal.write import OUTPUTS, compile_writer, generate
from ai.training.prose.prepare import encoded, vocabulary

if TYPE_CHECKING:
    from collections.abc import Sequence


def prepare(root: Path, observed: Sequence[str], articles: Sequence[int]) -> None:
    """Build the ordinary shared index. A page may have several paragraphs."""
    source = root / "training.txt"
    source.write_text("\n".join(observed) + "\n", encoding="utf-8")
    with redirect_stdout(io.StringIO()):
        build(source, root / "links" / "index")
    train = root / "prose" / "train"
    train.mkdir(parents=True, exist_ok=True)
    with (train / "pages").open("wb") as stream:
        array("I", articles).tofile(stream)


class Literal(unittest.TestCase):
    """Compare full compiled outputs including offsets, ties and witnesses."""

    exe: ClassVar[Path]
    root: Path = Path()

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile only once for the tiny trials."""
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = compile_writer(Path(tmp.name))

    @override
    def setUp(self) -> None:
        """Keep each check independent of the real corpus."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def observe(
        self, queries: Sequence[str], workers: int = 1, limit: int = 0
    ) -> dict[str, bytes]:
        """Compare every output with the independent Python counter."""
        out = self.root / "prose" / "dev"
        out.mkdir(exist_ok=True, parents=True)
        encoded(queries, vocabulary(self.root / "links" / "index"), out)
        generate(self.exe, self.root, "dev", workers, limit)
        with redirect_stdout(io.StringIO()):
            run(self.root, limit)
        name = f"dev.{limit}" if limit else "dev"
        return {
            k: (out.parent / "literal" / f"{name}.{k}").read_bytes() for k in OUTPUTS
        }

    def test_votes(self) -> None:
        """Changing both the width and the ballot can change the winner."""
        rows = [
            "early old right can finish",
            "early old right can cry",
            "early old right may win",
            "later old right may win",
        ]
        prepare(self.root, rows, [0, 0, 1, 3])
        a = self.observe(["early old right"])
        # Early, old and right occupy 2, 3 and 4 in the first training row.
        # Position 16 supplies the whole winner on two tokens.
        exact = Reply._make(RECORD.unpack_from(a["one"], 2 * RECORD.size))
        wider = Reply._make(RECORD.unpack_from(a["three"], 2 * RECORD.size))
        self.assertEqual(exact, Reply(3, 3, 2, 4, 1, 4, 2, 3))
        self.assertEqual(wider, Reply(2, 4, 3, 16, 2, 4, 2, 6))
        self.assertEqual(array("I", a["one.witnesses"]).tolist(), [4, 10, 16])
        self.assertEqual(a["three.witnesses"], b"")

    def test_end(self) -> None:
        """Do not count positions across a boundary or after an unknown Mass."""
        rows = ["prefix .", "word .", "more .", "prefix word prefix word", "prefix"]
        prepare(self.root, rows, [0, 1, 2, 2, 2])
        a = self.observe(["unseen .", "prefix word", ". word"])
        silent = Reply._make(RECORD.unpack_from(a["one"], 0))
        period = Reply._make(RECORD.unpack_from(a["three"], RECORD.size))
        absent = Reply._make(RECORD.unpack_from(a["three"], 3 * RECORD.size))
        isolated = Reply._make(RECORD.unpack_from(a["one"], 5 * RECORD.size))
        self.assertEqual(silent, SILENT.choice)
        self.assertEqual(period, Reply(1, 3, 3, 3, 3, 3, 3, 0))
        self.assertEqual(absent, SILENT.choice)
        self.assertEqual(isolated.width, 1)

    def test_prefix(self) -> None:
        """Changing unseen text, other requests or worker count cannot alter a reply."""
        rows = ["left a b c right", "left a b c end", "left a b c tail", "c alone"]
        prepare(self.root, rows, [0, 2, 3, 4])
        a = self.observe(["left a b c", "c alone"], workers=1)
        b = self.observe(
            ["left a b c extra still unknown", "other"], workers=4, limit=4
        )
        for key in ("one", "three"):
            self.assertEqual(a[key][: 4 * RECORD.size], b[key])
            self.assertEqual(a[key + ".witnesses"], b[key + ".witnesses"])
        self.assertEqual(a, self.observe(["left a b c", "c alone"], workers=4))

    def test_depth(self) -> None:
        """Match arbitrarily long suffixes, keeping every reaching article."""
        joint = " ".join(f"s{i}" for i in range(430))
        rows = [joint, joint, "alt " + joint, " ".join(joint.split()[56:])]
        prepare(self.root, rows, [0, 0, 1, 2])
        a = self.observe([joint, "alt " + joint])
        p = 429 * RECORD.size
        self.assertEqual(RECORD.unpack_from(a["one"], p)[:3], (430, 3, 2))
        self.assertEqual(RECORD.unpack_from(a["three"], p)[:3], (374, 4, 3))

    def test_population(self) -> None:
        """Never truncate votes, even where the witness ledger goes silent."""
        rows = ["copy a b c " + str(i) for i in range(256)] + ["another a b c x"]
        prepare(self.root, rows, list(range(len(rows))))
        a = self.observe(["copy a b c", "a b c"])
        for key in ("one", "three"):
            self.assertEqual(len(a[key + ".witnesses"]), 2 * 256 * 4)
            self.assertEqual(
                RECORD.unpack_from(a[key], 6 * RECORD.size)[:3], (3, 257, 257)
            )

    def test_ballot(self) -> None:
        """Stress branches with tied first columns and later lower-frequency wins."""
        tail = ["a b c"] * 5 + ["a b"] * 14 + ["a", "b", "c"]
        rows = ["word " + " ".join(words) for words in product(tail, repeat=2)]
        rows += [f"begin {i} common x {i % 7} {i % 3} . end" for i in range(900)]
        queries = ["word", "common x", "unknown common", "a b c", "c word"]
        queries += [
            " ".join(line)
            for line in chain.from_iterable(
                product("abc", repeat=i) for i in range(1, 7)
            )
        ]
        prepare(self.root, rows, [i // 2 for i in range(len(rows))])
        self.observe(queries, workers=4)

    def test_bad_records(self) -> None:
        """The reference rejects a shorter answer even with plausible witnesses."""
        prepare(self.root, ["a b", "a b", "c b"], [0, 1, 2])
        direct = Direct.prepare(self.root)
        with self.assertRaises(ValueError):
            direct.verify((1, 2), Reply(1, 3, 3, 3, 3, 3, 3, 0), 1)
        with self.assertRaises(ValueError):
            direct.verify((1, 2), Reply(2, 2, 2, 3, 2, 3, 2, 0), 3)
        with self.assertRaises(ValueError):
            direct.verify((1, 2), Reply(2, 2, 2, 3, 2, 3, 2, 1), 1)
