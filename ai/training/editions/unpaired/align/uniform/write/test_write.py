# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test alignment handoff and all paired score calculations on synthetic files."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.editions.unpaired.align.run import export, inventories
from ai.training.editions.unpaired.align.uniform.run import METHODS
from ai.training.editions.unpaired.align.uniform.write.issue import (
    controls,
    prepare,
    unpaired,
)
from ai.training.editions.unpaired.align.uniform.write.measure import (
    CONDITIONS,
    ORIGINAL,
    Review,
    measure,
    repeated,
)
from ai.training.editions.unpaired.controls import Inventories, load
from ai.training.editions.unpaired.seal import checksum
from ai.training.editions.unpaired.write.run import HEADER, Job, seal

PAIR = "bbe-ylt"
TEXT = "alpha beta gamma delta epsilon eta theta"


def training(cohort: Path, trial: Path) -> tuple[Job, Job]:
    """Offer distinct anonymous rows with a different ordering on each side."""
    root = cohort / PAIR
    root.mkdir(parents=True)
    x, y = root / "left.txt", root / "right.txt"
    x.write_text("a bee !\nc dot ?\ne fig .\n", encoding="utf-8")
    y.write_text("blue ant .\ngreen bee !\nred apple .\n", encoding="utf-8")
    for base, methods in (
        (root / "align", ("flat", "second")),
        (trial / "uniform", METHODS),
    ):
        a, b, _, _ = inventories(x, y, base)
        for method in methods:
            raw = "0\t2\t0 0\t1 1\n1\t0\t0 0\t1 1\n"
            if method != "first":
                raw += "2\t1\t0 0\t1 1\n"
            (base / f"{method}.rows").write_text(raw, encoding="ascii")
            export(base, method, a, b)
    return prepare(PAIR, cohort, trial)


def questions(root: Path) -> None:
    """Provide one seven-token reference with every possible visible opening."""
    words = TEXT.split()
    (root / "evaluation.tsv").write_text(
        f"0\tGEN\t1\t2\tsource\t{TEXT}\n", encoding="utf-8"
    )
    with (
        (root / "requests.tsv").open("w", encoding="utf-8") as requests,
        (root / "positions.tsv").open("w", encoding="utf-8") as positions,
    ):
        for k in range(8):
            print("source", " ".join(words[:k]), sep="\t", file=requests)
            print(0, k, 1, int(k < 2), sep="\t", file=positions)


def fake(path: Path, *, miss: bool) -> None:
    """Optionally lose the only eligible nonempty six on Strong alone."""
    path.parent.mkdir(parents=True, exist_ok=True)
    words = [*TEXT.split(), "[End]"]
    with path.open("w", encoding="utf-8") as f:
        f.write(HEADER)
        for k in range(8):
            correct = " ".join(words[k:] if k in {0, 6} else words[k : k + 6])
            strong = (
                "wrong gamma delta epsilon eta theta" if k == 1 and miss else correct
            )
            print(k, 0, 0, 0, 0, 0, strong, *([correct] * 6), sep="\t", file=f)


def fixture(cohort: Path, trial: Path, archive: Path) -> None:
    """Give the supplemental and main writers opposite errors in the two directions."""
    new = []
    main = []
    for job in training(cohort, trial):
        root = cohort / job.direction
        other = Job(
            job.direction, root, archive / job.direction, tuple(ORIGINAL.values())
        )
        (root / "pairs").mkdir(parents=True)
        questions(root)
        for name in other.conditions:
            other.train(name).write_text("row\ttext\n", encoding="utf-8")
            fake(other.ledger(name), miss=name == "second" and job.direction == PAIR)
        for name in job.conditions:
            fake(job.ledger(name), miss=name == "second" and job.direction != PAIR)
        seal(job, prompts=other.requests)
        seal(other)
        new.append(checksum(job.out / "forecasts.sha256"))
        main.extend(
            checksum(p)
            for p in (
                other.out / "forecasts.sha256",
                root / "positions.tsv",
                root / "evaluation.tsv",
            )
        )
    (trial / "write/issued.sha256").write_text("\n".join(new) + "\n", encoding="utf-8")
    (cohort / "pilot.issued.sha256").write_text(
        "\n".join(main) + "\n", encoding="utf-8"
    )


class Supplement(unittest.TestCase):
    """Keep the official results and the supplement in different directories."""

    def test_controls(self) -> None:
        """Sample identical observations together, and change every shuffled target."""
        data = Inventories([(w,) for w in "abcde"], [(w,) for w in "uvwxy"])
        second = [(i, 4 - i) for i in range(5)]
        result = controls(data, second[:4], second[:3], second)
        self.assertEqual(result["quota_first"], data.sample(second[:3], 3))
        self.assertEqual(len(result["quota_main"]), 3)
        self.assertEqual(len(result["quota_second"]), 3)
        shuffled = result["shuffle"]
        self.assertFalse(set(second) & set(shuffled))
        for k in (0, 1):
            self.assertCountEqual([p[k] for p in second], [p[k] for p in shuffled])

    def test_reversed(self) -> None:
        """Exchanging a discovery reverses both its indices and full-token ordering."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            a, b = training(root / "cohort", root / "trial")
            self.assertEqual(
                load(a.root / "slots/second.ids"), [(0, 2), (1, 0), (2, 1)]
            )
            self.assertEqual(
                load(b.root / "slots/second.ids"), [(0, 1), (1, 2), (2, 0)]
            )
            self.assertEqual(
                b.train("second").read_text(encoding="utf-8").splitlines()[0],
                "blue ant .\tc dot ?",
            )

    def test_book_pooling(self) -> None:
        """A gain and a loss can cancel in one book across the two directions."""
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            cohort, archive = base / "cohort", base / "main"
            trial = base / PAIR
            fixture(cohort, trial, archive)
            measure(PAIR, cohort, base, archive)
            rows = (trial / "write/paired.tsv").read_text(encoding="utf-8").splitlines()
            self.assertIn(
                "pilot\tsix\tsecond\tmain_second\t2\t1\t1\t1\t1\t2\t1\t1\t1\t0\t0", rows
            )
            (archive / PAIR / "second.tsv").write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "changed evidence"):
                measure(PAIR, cohort, base, archive)

    def test_association(self) -> None:
        """A change to Strong can coexist with invariant unpaired replies."""
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "a", Path(folder) / "b"
            fake(a, miss=False)
            fake(b, miss=True)
            unpaired(a, b)
            b.write_text(
                b.read_text(encoding="utf-8").replace("[End]", "oops"), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "Unpaired writer changed"):
                unpaired(a, b)

    def test_shortest_main(self) -> None:
        """A smallest official sample must match its original external ledger."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            job = Job(PAIR, root / "own", root / "trial", ())
            original = Review(
                PAIR, root / "published", job.out, CONDITIONS, root / "main"
            )
            for location in (job.root, original.root):
                (location / "pairs").mkdir(parents=True)
            original.train("second").write_text("a\tb\n", encoding="utf-8")
            job.train("quota_main").write_text("a\tb\n", encoding="utf-8")
            for name in ("first", "second"):
                job.train(name).write_text("a\tb\nc\td\n", encoding="utf-8")
                job.train("quota_" + name).write_text("c\td\n", encoding="utf-8")
            fake(original.ledger("main_second"), miss=False)
            fake(job.ledger("quota_main"), miss=False)
            repeated(job, original)
            fake(job.ledger("quota_main"), miss=True)
            with self.assertRaisesRegex(ValueError, "different answers"):
                repeated(job, original)
