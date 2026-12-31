"""Hold the spelling fixed and isolate a change of direction."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.corpus.links.lookup import References
from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.meaning.audit import Replay, stream
from ai.training.prose.opening.interior.meaning.ledger import (
    Question,
    Reference,
    questions,
    winners,
)
from ai.training.prose.opening.interior.meaning.report import Study, calculate
from ai.training.prose.opening.interior.meaning.run import HERE
from ai.training.prose.opening.interior.test_transfer import (
    QUERY,
    prepare_test,
    prepare_train,
)
from ai.training.prose.opening.run import compile_cpp


def labels(root: Path, answer: int) -> None:
    """Supply different destinations in reversed and forward donors."""
    folder = root / "links"
    for name, rows in (
        ("train.links", ["0\t5\t6\t2\t1\t2\t0\n", "1\t6\t7\t1\t1\t2\t0\n", ""]),
        ("dev.links", [f"0\t6\t7\t{answer}\t1\t2\t0\n"]),
        ("dev.targets", ["1\t400\texact\tFirst\n", "2\t501\texact\tSecond\n"]),
    ):
        data = "".join(rows).encode()
        starts = array("Q", [0])
        for row in rows:
            starts.append(starts[-1] + len(row))
        (folder / f"{name}.tsv").write_bytes(data)
        (folder / f"{name}.idx").write_bytes(starts)
    (root / "prose" / "dev" / "pages").write_bytes(array("I", [3]))
    area = root / "prose" / "overlap"
    area.mkdir(exist_ok=True)
    (area / "dev.rows").write_bytes(array("I", [0, 0]))


class Test(unittest.TestCase):
    """Check that the writer never observes editorial or future information."""

    def test_choice(self) -> None:
        """An exact three-position agreement beats the same three in reverse."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            prepare_train(root)
            prepare_test(root)
            transfer = compile_cpp(HERE.parent / "transfer.cpp", root)
            align = compile_cpp(HERE / "align.cpp", root)
            output = compile_cpp(HERE / "labels.cpp", root)
            candidate = root / "offers"
            attached = root / "reference"
            initial = [transfer, root, "dev", root, root / "dev"]
            write = [align, root, "dev", root, root, candidate]
            score = [output, root, "dev", root, candidate, attached]
            for cmd in (initial, write):
                subprocess.run(cmd, check=True, capture_output=True)
            raw = candidate.read_bytes()
            labels(root, 1)
            subprocess.run(score, check=True, capture_output=True)
            self.check_donors(root, candidate, attached)
            labels(root, 2)
            (root / "prose" / "dev" / "text").write_bytes(
                array("I", (0, 0, *QUERY, *range(50, 56), 0))
            )
            subprocess.run(write, check=True, capture_output=True)
            self.assertEqual(raw, candidate.read_bytes())
            subprocess.run(score, check=True, capture_output=True)
            reverse = calculate(attached).groups["single_main"].pairs["reverse"]
            self.assertEqual(reverse.totals()[:6], (1, 0, 1, 1, 0, 1))
            candidate.write_bytes(raw[:-4])
            self.assertNotEqual(
                subprocess.run(score, check=False, capture_output=True).returncode, 0
            )

    def check_donors(self, root: Path, candidate: Path, attached: Path) -> None:
        """Verify both the observed positions and the winning labels."""
        q, donors = next(questions(attached))
        expected = {(q.number, q.position): (q, donors)}
        with References("dev", root / "links") as records:
            audit = Replay(root, root, "dev", records, expected)
            _, actual = next(stream(candidate, {q.number}))
            b = next(ballots(root / "dev.ballots"))
            audit.compare(b, (0, 1, 2), actual)
            self.assertFalse(expected)
        self.assertEqual((q.word, q.position, q.width), (2, 6, 1))
        self.assertEqual(
            [(v.mass, v.aligned, v.reverse, v.key) for v in donors],
            [(2, 0, 2, 2), (2, 2, 0, 1)],
        )
        study = calculate(attached)
        result = study.groups["single_main"].pairs["reverse"]
        self.assertEqual(result.totals()[:6], (1, 1, 0, 1, 1, 0))
        self.assertEqual(study.coverage["single_verified"].correct["tie_site"], 1)

    def test_duplicates(self) -> None:
        """Require different articles and count each author occurrence once."""
        q = Question(8, 0, 3, 10, 4, 1, 5, 7, 3)
        a = Reference(1, 12, 1, 5, 1, 3, 0, 0, 4, 2, 0, 2, 1, 1, 1)
        b = Reference(2, 32, 1, 4, 4, 1, 1, 1, 5, 1, 1, 2, 5, 1, 1)
        c = a._replace(site=3, at=48, page=3, row=2)
        self.assertEqual(winners([a, b, c])[:3], [b, a, a])
        s = Study()
        for i in range(2):
            s.consume(q._replace(number=8 + i), [a, b])
        self.assertNotIn("single_main", s.groups)
        for i in range(2):
            s.consume(q._replace(number=10 + i), [a, b, c])
        g = s.groups["single_main"]
        self.assertEqual((g.n, g.different_page, g.disagreement), (1, 1, 1))
        self.assertEqual(s.groups["single_ambiguous"].n, 2)
        self.assertEqual(g.pairs["majority"].totals()[:6], (1, 1, 0, 1, 1, 0))
        self.assertEqual(g.pairs["mass_order"].totals()[:6], (1, 0, 0, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
