# ruff: file-ignore[pytest-unittest-assertion]
"""Check signed link offsets, ambiguous names, article exclusion and order."""

from __future__ import annotations

import csv
import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.shorter.run import directory
from ai.training.prose.run import compile_program

type Table = dict[str, dict[str, int]]


def records(path: Path, values: list[int]) -> None:
    """Write one of the unsigned shared files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(array("I", values).tobytes())


def text(path: Path, rows: list[list[int]]) -> list[int]:
    """Return the positions of paragraphs in the illustrative corpus."""
    words = [0, 0]
    starts = [len(words)]
    for line in rows:
        words.extend([*line, 0])
        starts.append(len(words))
    records(path / "text", words)
    records(path / "starts", starts)
    return starts


def labels(path: Path, rows: list[str]) -> None:
    """Write separate displays and their row offsets."""
    index = [0]
    with path.with_suffix(".tsv").open("wb") as stream:
        for line in rows:
            stream.write(line.encode())
            index.append(stream.tell())
    path.with_suffix(".idx").write_bytes(array("Q", index).tobytes())


def read(path: Path) -> Table:
    """Read a grouped table."""
    with path.open(encoding="utf-8") as stream:
        result: Table = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            key = row.pop("group")
            result[key] = {k: int(v) for k, v in row.items()}
        return result


class TestLinks(unittest.TestCase):
    """Check the isolated scorer on a small invented ledger."""

    def test_exclusion(self) -> None:
        """Keep one vote per article and delete every use by the donor."""
        with TemporaryDirectory(dir=directory(pilot=True)) as folder:
            base = Path(folder)
            path = base / "prose"
            ledger = path / "returns"
            files = base / "links"
            sources(path, files)
            decisions(path, ledger)
            exe = compile_program("returns/shorter/links", base)
            subprocess.run(
                [exe, base, "dev", ledger, files, ledger / "dev"],
                check=True,
                capture_output=True,
            )
            position = read(ledger / "dev.positions.tsv")
            movement = position["unrestricted.E6.unequal"]
            self.assertEqual(
                (movement["n"], movement["match"], movement["other_mass"]), (6, 6, 3)
            )
            self.assertEqual(
                (movement["gain"], movement["loss"], movement["up"]), (6, 0, 3)
            )
            self.assertEqual(position["combined.E24.unequal"]["n"], 6)
            self.assertEqual(position["support.D.unequal"]["match"], 1)
            self.assertEqual(position["added.D.unequal"]["control"], 0)
            elsewhere = read(ledger / "dev.aliases.tsv")
            self.assertEqual(elsewhere["unrestricted.all"]["labeled"], 2)
            self.assertEqual(elsewhere["support.elsewhere"]["alias"], 1)
            self.assertEqual(elsewhere["added.direct"]["alias"], 0)
            compared = read(ledger / "dev.references.tsv")
            reference = compared["unrestricted.all24.varied"]
            self.assertEqual(reference["n"], 3)
            self.assertEqual(reference["gain"], 3)
            self.assertEqual(reference["majority_gain"], 3)
            self.assertEqual(reference["majority_loss"], 0)


def sources(path: Path, files: Path) -> None:
    """Write donor articles and unambiguous links for both splits."""
    # Source has one token at its repeated position, target two.
    # The reference on word 9 shifts by one. Another line on that
    # same source page gives word 9 a different meaning. Subsequent
    # articles vote 2, 2, 1 even though article 1 has two labels.
    train = [[1, 2, 3, 4, 5, 6, 1, 8, 9, 10, 11], *([[9]] * 5)]
    text(files / "index", train)
    records(files / "index" / "counts", list(range(18)))
    records(path / "train" / "pages", [0, 0, 1, 1, 2, 3])
    labels(
        files / "train.links.raw",
        [
            "0\t5\t6\t5\t0\t0\t0\n0\t7\t8\t6\t0\t0\t1\n0\t8\t9\t1\t0\t0\t2\n",
            *(f"{i}\t0\t1\t{k}\t0\t0\t0\n" for i, k in enumerate((3, 2, 1, 2, 1), 1)),
        ],
    )
    labels(
        files / "dev.targets.raw",
        [f"{i}\t{i}\texact\tname-{i}\n" for i in range(1, 9)],
    )
    labels(
        files / "dev.links.raw",
        [
            "0\t0\t2\t4\t0\t0\t0\n",
            *[
                ("2\t0\t2\t8\t0\t0\t0\n" if i == 2 else "")
                + "".join(
                    f"{i}\t{a}\t{b}\t{k}\t0\t0\t{n}\n"
                    for n, (a, b, k) in enumerate(
                        (
                            (6, 7, 5),
                            (7, 9, 4),
                            (9, 10, 6),
                            (10, 11, 1),
                            (12, 13, 7),
                        ),
                        1,
                    )
                )
                for i in (1, 2, 3)
            ],
        ],
    )


def decisions(path: Path, ledger: Path) -> None:
    """Make the same movement on three different recipient articles."""
    # The proposed return is paraphrased. Its first occurrence is
    # labeled directly on one page and earlier on a different page.
    # Row 3 must not inherit the previous page's label.
    row = [12, 13, 2, 3, 4, 5, 6, 14, 15, 16, 9, 10, 11]
    starts = text(path / "dev", [[12, 13], row, row, row])
    records(path / "dev" / "pages", [0, 0, 1, 2])
    one = [0] * (8 * 41)
    records(path / "overlap" / "dev.rows", [0] * 8)
    votes: list[int] = []
    replies: list[int] = []
    addition: list[int] = []
    for r in (1, 2, 3):
        i = starts[r] + 6 - r - 3
        one[8 * i : 8 * i + 8] = [3, 1, 1, 6, 1, 6, 1, 0]
        d = [i, 6, 0, 2, 0, 1, 2 + 256 + 65536]
        chosen = [6, 12, 13, 8, 9, 10]
        votes.extend([*d, 1, 1, 1, *chosen, *([0] * 12)])
        if r < 3:
            replies.extend([i, *chosen])
        if r == 2:
            addition.extend([*d, *chosen, 0, 0])
    records(path / "literal" / "dev.one", one)
    records(ledger / "dev.one.all", votes)
    records(ledger / "support" / "dev.whole.replies", replies[:7])
    records(ledger / "dev.replies", replies)
    records(ledger / "dev.additions", addition)
