"""Test the hidden-word boundary and symmetric pair counts."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from itertools import combinations, product
from pathlib import Path

from ai.training.prose.opening.interior.meaning.ledger import (
    QUESTION,
    REFERENCE,
    Question,
    Reference,
)
from ai.training.prose.opening.interior.meaning.placement.audit import Inspection
from ai.training.prose.opening.interior.meaning.placement.outcomes import (
    Candidate,
    Event,
    Set,
    events,
    join,
    representatives,
)
from ai.training.prose.opening.interior.meaning.placement.report import (
    All,
    Panel,
    comparable,
)
from ai.training.prose.opening.interior.meaning.placement.run import HERE, records
from ai.training.prose.opening.interior.meaning.test_meaning import labels
from ai.training.prose.opening.interior.test_transfer import (
    NEW,
    OLD,
    QUERY,
    Q,
    prepare_test,
    prepare_train,
)
from ai.training.prose.opening.run import compile_cpp

QA = Question(Q, 0, 6, 10, 2, 1, 1, 7, 2)
R = Reference(0, 7, 1, 2, 0, 2, 0, 2, 2, 0, 0, 7, 2, 1, 1)
S = Reference(1, 38, 1, 2, 2, 0, 2, 0, 3, 2, 1, 8, 1, 1, 1)


def synthetic(bits: tuple[int, ...]) -> Event:
    """Assign independent observed outcomes to each of four articles."""
    choices = []
    for i, mark in enumerate(bits):
        same = bool(mark & 1)
        sample = S if same else R
        words = NEW if mark & 2 else (99, *NEW[1:])
        choices.append(Candidate(sample._replace(page=i), words, same))
    return Event(QA, choices, any(v.same for v in choices), NEW, unseen=False)


class Test(unittest.TestCase):
    """Require every proposed continuation to stay fixed as labels and references change."""

    def test_commitment(self) -> None:
        """Use the training-only stage, then alter all future positions and the title."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            prepare_train(root)
            prepare_test(root)
            transfer = compile_cpp(HERE.parents[1] / "transfer.cpp", root)
            all_sites = compile_cpp(HERE / "all.cpp", root)
            dest = root / "offers"
            subprocess.run(
                [transfer, root, "dev", root, root / "dev"],
                check=True,
                capture_output=True,
            )
            command = [all_sites, root, "dev", root, root, dest]
            subprocess.run(command, check=True, capture_output=True)
            original = dest.read_bytes()
            self.check_choices(root, dest)
            labels(root, 2)
            (root / "prose" / "dev" / "text").write_bytes(
                array("I", (0, 0, *QUERY, *range(50, 56), 0))
            )
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(dest.read_bytes(), original)
            dest.write_bytes(original[:-4])
            with self.assertRaises(ValueError):
                list(records(dest))

    def check_choices(self, root: Path, dest: Path) -> None:
        """Check that the label changes the comparison only after the words are fixed."""
        offer = next(records(dest))
        self.assertEqual(Inspection(root, root, "dev").examine(offer), 3)
        self.assertEqual((offer.words(0), offer.words(1)), (OLD, NEW))
        group = Set("single_main", QA, [R, S])
        panel = Panel()
        event = join(offer, group, NEW, unseen=False)
        panel.add(event)
        panel.verify()
        self.assertEqual(panel.paired["earliest_next"].totals()[:6], (1, 0, 1, 1, 0, 0))
        self.assertEqual(panel.paired["earliest_six"].totals()[:6], (1, 1, 1, 0, 1, 0))
        self.assertEqual(panel.pairs6.totals(), (1, 1, 0, 0, 0, 1, 0, 1))
        other = join(offer, group._replace(q=QA._replace(key=2)), NEW, unseen=False)
        panel.add(other)
        panel.verify()
        self.assertEqual(panel.paired["earliest_six"].totals()[:6], (2, 2, 1, 1, 1, 1))
        self.assertEqual(panel.paired["first_page_six"].n, 1)
        with self.assertRaises(ValueError):
            offer.words(100)

    def test_pairs(self) -> None:
        """Transpose each table and check every pair directly across all assignments."""
        for bits in product(range(4), repeat=4):
            event = synthetic(bits)
            transpose = synthetic(tuple((x % 2) * 2 + x // 2 for x in bits))
            left, right = All(), All()
            left.add(event, 1)
            right.add(transpose, 1)
            self.assertEqual(left, right)
            pairs = sum(x ^ y == 3 for x, y in combinations(bits, 2))
            wins = sum({x, y} == {0, 3} for x, y in combinations(bits, 2))
            self.assertEqual((left.wins, left.losses), (wins, pairs - wins))

    def test_first(self) -> None:
        """Use the first ambiguity even when the correct destination is missing."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "offers"
            miss = S._replace(key=3, flags=0)
            with path.open("wb") as stream:
                for i, candidate in enumerate((miss, S, S)):
                    stream.write(QUESTION.pack(*QA._replace(number=Q + i)))
                    for x in (R, candidate):
                        stream.write(REFERENCE.pack(*x))
            groups = list(events(path))
            primary = [q for q in groups if q.relation == "single_main"]
            self.assertEqual(primary, [Set("single_main", QA, [R, miss])])
            leaders = [q.q.number for q in groups if q.relation == "single_leaders"]
            self.assertEqual(leaders, [Q + 1])

    def test_equal(self) -> None:
        """Use one observation per donor article and require equal Mass and alignment counts."""
        modified = R._replace(key=1)
        self.assertEqual(representatives([R, modified, S]), [R, S])
        group = synthetic((0, 1))
        a, b = group.pair()
        self.assertIsNone(comparable(a, b))
        c = Candidate(S._replace(aligned=0), NEW, same=True)
        self.assertEqual(comparable([*a, c], b), (c, b[0]))
        terminated = group._replace(answer=(*NEW[:5], 0))
        panel = Panel()
        panel.add(terminated)
        panel.verify()
        self.assertEqual(panel.pairs6.n, 0)
        self.assertIsNone(terminated.reciprocal(six=True))


if __name__ == "__main__":
    unittest.main()
