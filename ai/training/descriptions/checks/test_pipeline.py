# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise each scoring path on a complete miniature corpus with missing data."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest.mock import patch

from ai.training.descriptions.checks import ledger, overlay, requests
from ai.training.descriptions.checks.crosscheck import lines
from ai.training.descriptions.checks.inventory import Found, Pieces


def rows(path: Path, entries: list[str]) -> None:
    """Preserve empty rows and final delimiters exactly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(entries) + "\n", encoding="utf-8")


def corpus(folder: Path) -> Path:
    """Use one novel label, one known, one missing P, one missing D and one neither."""
    data = folder / "descriptions"
    work = data / "checks"
    rows(data / "dev.first.txt", ["red valley", "green", "unlabelled", "", ""])
    rows(data / "dev.clean.txt", ["red town now", "green", "", "answer", ""])
    rows(
        data / "dev.clean.meta",
        [
            f"{i}\t100\t-\t{s}"
            for i, s in enumerate(("present", "present", "null", "present", "empty"))
        ],
    )
    rows(
        folder / "links/dev.pages",
        [f"{i}\t100\t-\t-\t{min(i, 3)}\t{min(i + 1, 3)}\t-" for i in range(5)],
    )
    overlap = folder / "prose/overlap"
    overlap.mkdir(parents=True)
    (overlap / "dev.rows").write_bytes(bytes(6 * 4))
    rows(
        work / "dev.truth.tsv",
        [
            "\t".join(("ordinal", *Found._fields, "top", *Pieces._fields)),
            "0\t0\t0\t0\t0\t0\t2\t0\t0\t0",
            "1\t4\t8\t7\t1\t1\t1\t0\t0\t0",
            "2\t0\t0\t0\t0\t0\t0\t0\t0\t0",
            "3\t1\t4\t6\t0\t0\t1\t0\t0\t0",
            "4\t0\t0\t0\t0\t0\t0\t0\t0\t0",
        ],
    )
    rows(
        work / "dev.truth.prefix.tsv",
        [
            "\t".join(("ordinal", "cut", *Found._fields)),
            "0\t1\t0\t0\t0\t0",
            "0\t2\t1\t2\t3\t0",
            "0\t3\t0\t0\t0\t0",
            "1\t1\t0\t0\t0\t0",
            "3\t1\t0\t0\t0\t0",
        ],
    )
    return data


def proposals(data: Path) -> None:
    """Supply a pass, an intentional End and a limit on an otherwise exact answer."""
    blank = [
        ("town", "red town now", "red town now", None),
        ("green", "green", None, "blue"),
        ("a", "a", None, None),
        ("answer", "answer", None, None),
        ("", "", None, None),
    ]
    prefix = [
        ("other", "town now", "town now", None),
        ("now", "now", None, "wrong"),
        ("", "", False, None),
        ("", "", None, None),
        ("", "", None, None),
    ]
    for col, name in enumerate((*overlay.BASES, *overlay.SPARSE)):
        parent = data / ("write" if name in overlay.BASES else "meaning")
        for mode, cases in (("blank", blank), ("prefix", prefix)):
            output = []
            example_keys = [(0, 1), (0, 2), (0, 3), (1, 1), (3, 1)]
            for j, answers in enumerate(cases):
                i, k = example_keys[j] if mode == "prefix" else (j, 0)
                s = answers[col]
                state = "pass" if s is None else "limit" if s is False else "end"
                output.append(f"{i}\t{k}\t{state}\t{s or ''}")
            rows(parent / f"dev.{name}.{mode}.tsv", output)


class TestWholeTrial(unittest.TestCase):
    """Exercise the ordinary readers without replacing any decisions or scorers."""

    @override
    def setUp(self) -> None:
        """Redirect the corpus and output directories only."""
        base = Path(self.enterContext(TemporaryDirectory()))
        self.data = corpus(base)
        self.work = self.data / "checks"
        self.enterContext(patch.object(ledger, "DATA", self.data))
        self.enterContext(patch.object(overlay, "DATA", self.data))
        self.enterContext(patch.object(requests, "WORK", self.work))
        proposals(self.data)

    def test_separate_release(self) -> None:
        """Issue a whole roster before any other row exists in the source."""
        root = Path(self.enterContext(TemporaryDirectory()))
        work = root / "checks"
        rows(root / "dev.first.txt", ["one two", "", "third", "last"])
        self.enterContext(patch.object(requests, "DATA", root))
        self.enterContext(patch.object(requests, "WORK", work))
        self.enterContext(redirect_stdout(io.StringIO()))
        blank = requests.release("dev")
        self.assertEqual(
            blank.read_text(encoding="utf-8"),
            "0\t0\tone two\t\n1\t0\t\t\n2\t0\tthird\t\n3\t0\tlast\t\n",
        )
        with self.assertRaises(FileNotFoundError):
            requests.release("dev", partial=True)
        labels = root / "dev.clean.txt"
        rows(labels, ["show both", "no text"])
        with self.assertRaises(ValueError):
            requests.release("dev", partial=True)
        self.assertFalse((work / "dev.prefix.tsv").exists())
        rows(labels, ["show both", "no text", "", "stop"])
        opened = requests.release("dev", partial=True)
        self.assertEqual(
            opened.read_text(encoding="utf-8"),
            "0\t1\tone two\tshow\n0\t2\tone two\tshow both\n"
            "1\t1\t\tno\n1\t2\t\tno text\n3\t1\tlast\tstop\n",
        )
        for output in (blank, opened):
            requests.verify(output.with_suffix(".sha256"), output)

    def test_missing_and_issued(self) -> None:
        """Compare conditional gains and full scores in both writing modes."""
        for mode in ("blank", "prefix"):
            overlay.issue("dev", mode)
            with redirect_stdout(io.StringIO()):
                overlay.score("dev", mode)
            part = mode == "prefix"
            scores = {
                r["writer"]: r
                for r in lines(self.work / f"dev.{mode}.meaning.scores.tsv")
            }
            self.assertEqual(
                int(scores["meaning-on-shared"]["exact"]), 3 if part else 2
            )
            self.assertEqual(int(scores["meaning"]["exact"]), 1)
            self.assertEqual(int(scores["meaning"]["passed"]), 2 if part else 1)
            self.assertEqual(int(scores["meaning-on-shared"]["limited"]), int(part))
            conditional = list(lines(self.work / f"dev.{mode}.meaning.issued.tsv"))
            target = next(
                r
                for r in conditional
                if r["group"] == "paired"
                and r["base"] == "shared"
                and r["writer"] == "meaning"
            )
            self.assertEqual(int(target["win"]), 1)
            self.assertEqual(int(target["loss"]), int(part))
            self.assertEqual(int(target["n"]), 2 if part else 1)
            raw = self.data / "meaning" / f"dev.meaning.{mode}.tsv"
            raw.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                overlay.score("dev", mode)
