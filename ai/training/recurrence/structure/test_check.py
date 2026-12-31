"""Exercise the independent search at row edges and input chunk boundaries."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path
from unittest.mock import patch

from ai.training.recurrence.ledger import Trial, numbers, records
from ai.training.recurrence.structure import collect
from ai.training.recurrence.structure.absence import compile_check, queries
from ai.training.recurrence.structure.reuse import propose
from ai.training.recurrence.structure.test_structure import index
from ai.training.recurrence.survey import prepare


@unittest.skipUnless(shutil.which("g++"), "C++ compiler unavailable")
class Sequential(unittest.TestCase):
    """Check that equivalent negative and positive claims are distinguished."""

    def test_scan(self) -> None:
        """Split a training phrase over a read boundary and vary terminal End."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            t = index(["red blue a b c red blue", "tail"], path)
            exe = path / "test"
            table = path / "queries"
            compile_check(exe)
            middle = tuple(t.encode(["a", "b", "c"]))
            tail = tuple(t.encode(["tail"]))
            absent = tuple(t.encode(["c", "red", "blue", "tail"]))
            words = [*t.words, "unknown"]
            text = path / "fixture"
            padding = (1 << 20) - 4
            raw = array("I", [0] * (2 + padding))
            raw.extend(t.text[2:])
            text.write_bytes(raw.tobytes())
            self.assertEqual(
                queries(
                    path, words, {middle: {tail, (len(t.words),)}, absent: set()}, table
                ),
                [middle, absent],
            )
            hit, out = subprocess.check_output(
                [exe, table, text], text=True
            ).splitlines()
            self.assertEqual(numbers(hit), (0, padding, 2))
            self.assertEqual(numbers(out), (2, padding + 2, 8, 1))
            examples: list[set[tuple[int, ...]]] = [{()}, {(0,)}, {tail, (0,)}]
            for endings in examples:
                queries(path, words, {middle: endings}, table)
                outcome = subprocess.run(
                    [exe, table, text], capture_output=True, text=True, check=False
                )
                self.assertEqual(outcome.returncode, 1)
                self.assertIn("recovered", outcome.stderr)


@unittest.skipUnless(shutil.which("g++"), "C++ compiler unavailable")
class Exact(unittest.TestCase):
    """Test a full P competing with longer donors sharing its complete ends."""

    def test_vote(self) -> None:
        """Require exact precedence and different column and whole choices."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            t = index(
                [
                    "red a b w c d e red tail",
                    "green a b w c d e green tail",
                    "blue a b x w c d e absent one",
                    "black a b x w c d e absent two",
                    "gray a b x w c d e absent three",
                ],
                path,
            )
            prepare(path, path)
            (path / "frames").write_text("1 2 3 4 5 0 5 2\n", encoding="utf-8")
            sites = array(
                "I", [0, 7, 1, 0, 1, 7, 1, 0, 2, 8, 1, 6, 3, 8, 1, 6, 4, 8, 1, 6]
            )
            (path / "sites").write_bytes(sites.tobytes())
            with (path / "dev.requests").open("w", encoding="utf-8") as f:
                for i, text in enumerate(
                    (
                        "blue gray a b w c d e",
                        "green red a b w c d e",
                        "blue gray a b one w c d e",
                    )
                ):
                    ids = t.encode(text.split())
                    print(i, len(ids), *ids, 1, 2, 0, file=f)
            (path / "dev.tsv").write_text(
                "header\n"
                + "".join(f"{i} {q} 0 2 2 3 5 5 2\n" for i, q in enumerate((8, 8, 9))),
                encoding="utf-8",
            )
            output = path / "exact"
            binary = path / "writer"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    Path(__file__).with_name("exact.cpp"),
                    "-o",
                    binary,
                ],
                check=True,
            )
            subprocess.run([binary, path, path, "dev", output], check=True)
            a, b, c = records(output)
            self.assertEqual((a["exact"], a["sites"], a["matched"]), ("1", "2", "6"))
            self.assertEqual(a["move_vote"], "2 0 0 0")
            self.assertEqual(a["literal_vote"], "1 1 0 0")
            self.assertEqual(
                numbers(a["move"]), (*t.encode(["blue", "gray", "tail"]), 0)
            )
            self.assertEqual(
                numbers(b["move"]), (*t.encode(["green", "red", "tail"]), 0)
            )
            self.assertEqual((c["exact"], c["sites"], c["matched"]), ("0", "5", "6"))
            self.assertEqual(c["move"], a["move"])
            self.assertEqual(c["step_vote"], "1 1 2 6")
            self.assertEqual(numbers(c["step"]), (*t.encode(["absent", "one"]), 0))


class PairedReuse(unittest.TestCase):
    """Test the short paths in the second whole-passage check."""

    def test_donor(self) -> None:
        """Change the prompt while holding the training site fixed."""
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            base = home / "index"
            base.mkdir()
            t = index(["red a b c d e of red is nice here", "green blue"], base)
            (home / "sites").write_bytes(array("I", [0, 6, 1, 1]).tobytes())
            (home / "frames").write_text("1 2 3 4 5 0 1 1\n", encoding="utf-8")
            with (
                patch.object(collect, "DATA", home),
                patch.object(collect, "SOURCE", home),
            ):
                pool = collect.Sites()
            actual = tuple(t.encode(["of", "green", "blue", "is", "nice", "here"]))
            output = " ".join(str(x) for x in actual)
            literal = " ".join(str(w) for w in t.text[t.starts[0] + 6 : t.starts[1]])
            d = dict.fromkeys(("move", "after", "step", "after_step"), output)
            d.update(
                row="0",
                w="2",
                move_vote="1 0 0 1",
                step_vote="1 0 0 1",
                literal=literal,
                column=literal,
            )
            for origin, position, expected in (
                ("green blue a b c d e", "0 1", "direct"),
                ("green blue a b of c d e", "-1 -1", "absent-P"),
                ("green blue a b of c d e", "5 0", "elsewhere"),
            ):
                p = tuple(t.encode(origin.split()))
                d.update(cut=str(len(p)), exact=str(int(expected == "direct")))
                trial = Trial(
                    0,
                    len(p),
                    p,
                    actual,
                    clear=True,
                    data=d,
                    fixed={},
                    replies={"move": actual, "end_whole": ()},
                )
                move, step = propose(pool, trial, d, position)
                self.assertEqual((move.method, step.method), ("move", "step"))
                for case in (move, step):
                    self.assertEqual(case.group, expected)
                    self.assertEqual(case.pattern.tail, actual[3:])
                    self.assertEqual(case.scores, (1, 0, 1, 0, 0))
