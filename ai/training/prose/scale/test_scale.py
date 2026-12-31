# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Self-contained checks for the nested article and opening draws."""

from __future__ import annotations

import hashlib
import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.prose import prepare
from ai.training.prose.scale.build import ORDER, filtered
from ai.training.prose.scale.draw import offsets, publish, questions
from ai.training.prose.scale.shared import (
    TAGS,
    folder,
    group,
    included,
    sample,
    training,
)

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


class Selection(unittest.TestCase):
    """Check the two nested halves and article-relative positions."""

    def test_ladders(self) -> None:
        """The low twelve digest bits determine the exact membership sets."""
        observed = set()
        for page_id in range(16000):
            code = group(page_id, pilot=False)
            observed.add(code)
            key = int(
                hashlib.sha256(f"scale.prose.train.{page_id}".encode()).hexdigest()[
                    -3:
                ],
                16,
            )
            wanted = {"full"}
            for d in (2, 8, 64, 512, 4096):
                if key % 2048 < 4096 // d:
                    wanted.add(("a" if key < 2048 else "b") + str(d))
            self.assertEqual({tag for tag in TAGS if included(tag, code)}, wanted)
        self.assertEqual(observed, set(range(10)))

    def test_offsets(self) -> None:
        """The short articles have no duplicate added cuts or biased starts."""
        dense = 0
        for article in range(1, 257):
            for n in (1, 2, 4, 11, 12, 19, 1001):
                first, added = offsets(article, n)
                key = int(
                    hashlib.sha256(f"scale.prose.cut.{article}".encode()).hexdigest(),
                    16,
                )
                self.assertEqual(first, key % n)
                self.assertNotIn(first, added)
                self.assertEqual(sorted(set(added)), added)
                if added:
                    dense += 1
                    self.assertEqual(len(added), min(n, 12) - 1)
                    self.assertTrue(all(0 <= i < n for i in added))
        self.assertGreater(dense, 0)

    def test_paths(self) -> None:
        """An unknown key cannot redirect a writer to another workspace."""
        root = Path("nowhere")
        self.assertEqual(training(root, "full"), root)
        self.assertEqual(sample(root, "test", "free"), folder(root) / "test.free.tsv")
        with self.assertRaises(ValueError):
            sample(root, "train")
        with self.assertRaises(ValueError):
            sample(root, "test", "other")
        with self.assertRaises(ValueError):
            included("other", 1)
        with self.assertRaises(ValueError):
            training(root, "A2")
        with self.assertRaises(ValueError):
            offsets(0, 0)

    def test_overwrite(self) -> None:
        """Reject a second draw if it would change the first."""
        dest = Path(self.enterContext(TemporaryDirectory()))
        work = dest / "stage"
        work.mkdir()
        p = work / "decisions"
        p.write_bytes(b"hello")
        publish([p], dest)
        p.write_bytes(b"hello")
        publish([p], dest)
        p.write_bytes(b"bye")
        with self.assertRaises(ValueError):
            publish([p], dest)
        self.assertEqual((dest / p.name).read_bytes(), b"hello")


def invented(base: Path) -> list[list[str]]:
    """Use empty pages, identical triples, nonletters and one list exceeding 16k."""
    data = []
    links = base / "links"
    links.mkdir()
    with (
        (links / "train.txt").open("w", encoding="utf-8") as f,
        (links / "train.ids").open("w", encoding="ascii") as ids,
        (links / "train.pages").open("w", encoding="utf-8") as pages,
    ):
        start = 0
        for i in range(41):
            rows = (
                []
                if i % 7 == 0
                else [
                    "Echo Echo Echo Echo .",
                    f"Echo Echo Echo SS {i} ß",
                    f"item {i} .",
                ]
            )
            if i == 1:
                rows.append(" ".join(["Echo"] * 17000))
            stop = start + len(rows)
            label = 81788 - i
            print(
                label, 1, 2, i, start, stop, "écho", f"source/{i}", sep="\t", file=pages
            )
            for row in rows:
                print(row, file=f)
                print(label, file=ids)
            data.append(rows)
            start = stop
    with redirect_stdout(io.StringIO()):
        build(links / "train.txt", links / "index")
    prepare.build("train", links, base / "prose")
    folder(base).mkdir(parents=True)
    (folder(base) / "groups").write_bytes(bytes(i % 10 for i in range(len(data))))
    return data


def numbers(path: Path) -> Words:
    """Read an entire tiny projection without sharing its production reader."""
    ids = array("I")
    ids.frombytes(path.read_bytes())
    return tuple(ids)


class Projection(unittest.TestCase):
    """Check projected bytes independently and reject damaged source addresses."""

    base: ClassVar[Path]
    stage: ClassVar[Path]
    lines: ClassVar[list[list[str]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build all projections once for the small synthetic corpus."""
        cls.base = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.stage = cls.base / "stage"
        cls.lines = invented(cls.base)
        with redirect_stdout(io.StringIO()):
            filtered(cls.base, cls.stage)

    def test_physical_order(self) -> None:
        """A direct sort of all new positions must give exactly the selected sites."""
        original = Index(self.base / "links/index")
        for tag in ORDER:
            root = self.stage / tag
            path = root / "links/index"
            words = [0, 0]
            starts = [2]
            pages = []
            members = [i for i in range(len(self.lines)) if included(tag, i % 10)]
            for j, i in enumerate(members):
                for row in self.lines[i]:
                    words.extend(original.encode(row.split()))
                    words.append(0)
                    starts.append(len(words))
                    pages.append(j)
            self.assertEqual(numbers(path / "text"), tuple(words))
            self.assertEqual(numbers(path / "starts"), tuple(starts))
            self.assertEqual(numbers(root / "prose/train/pages"), tuple(pages))
            self.assertEqual(numbers(root / "prose/train/original"), tuple(members))
            records = sorted(
                (words[p], words[p - 1], words[p - 2] if words[p - 1] else 0, p)
                for p in range(2, len(words))
                if words[p]
            )
            self.assertEqual(numbers(path / "positions"), tuple(r[-1] for r in records))
            wanted = tuple(
                sum(x[0] < i for x in records) for i in range(len(original.words) + 1)
            )
            self.assertEqual(numbers(path / "counts"), wanted)

    def test_questions(self) -> None:
        """Ensure every legal opening ends exactly at the selected ordinal."""
        dest = self.base / "prose/dev"
        dest.mkdir()
        (dest / "starts").hardlink_to(self.base / "links/index/starts")
        (dest / "pages").hardlink_to(self.base / "prose/train/pages")
        (self.base / "links/dev.pages").hardlink_to(self.base / "links/train.pages")
        choices = list(questions(self.base, "dev"))
        requested = [o for o, main, _ in choices if main]
        self.assertEqual(
            [o.page for o in requested], [i for i, p in enumerate(self.lines) if p]
        )
        self.assertEqual(
            [o.n for o, _, _ in choices], sorted({o.n for o, _, _ in choices})
        )
        positions = numbers(self.base / "links/index/starts")
        for o, main, free in choices:
            self.assertEqual(o.n, positions[o.row] + o.cut - o.row - 3)
            self.assertGreater(o.cut, 0)
            self.assertLess(o.cut, positions[o.row + 1] - positions[o.row])
            if free:
                self.assertTrue(main)

    def test_wrong_post(self) -> None:
        """An end of article is ineligible as a real spelling position."""
        original = self.base / "links/index/positions"
        data = original.read_bytes()
        tmp = Path(self.enterContext(TemporaryDirectory()))
        paths = [tmp / tag for tag in ORDER]
        for path in paths:
            (path / "links/index").mkdir(parents=True)
            (path / "prose/train").mkdir(parents=True)
        try:
            size = (self.base / "links/index/text").stat().st_size // 4
            original.write_bytes((size - 1).to_bytes(4, "little") + data[4:])
            completed = subprocess.run(
                [
                    self.stage / "prose/scale/filter",
                    self.base,
                    folder(self.base) / "groups",
                    *paths,
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn(b"Posting outside article", completed.stderr)
        finally:
            original.write_bytes(data)
