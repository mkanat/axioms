"""Small invented exchanges for checking both directions and group exclusions."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.movement_letters.motions import Rotation, possible
from ai.training.movement_letters.panels import Reference
from ai.training.movement_letters.rotations import checks, study
from ai.training.movement_letters.rotations.model import Evidence, render, rotations
from ai.training.movement_letters.rotations.samples import Pair
from ai.training.movement_letters.rotations.study import exclusions


class Exchanges(unittest.TestCase):
    """No corpora are required for these checks."""

    def test_projection(self) -> None:
        """Match the original search, including both length caps and no-ops."""
        for body in ("aaaaa", "abcdz", "a" * 12 + "b" * 24 + "zz", "abababac"):
            cuts = tuple(rotations(body + "?"))
            self.assertEqual(cuts, tuple(c for _, c in possible(body)))
            for cut in cuts:
                self.assertIn(cut, rotations(render(cut, ".")))
        self.assertFalse(tuple(rotations("abcd.")))
        self.assertFalse(tuple(rotations("aaaaa.")))

    def test_pair(self) -> None:
        """Two explanations require independent evidence for both edges on both sides."""
        long = Rotation("abc", "bc", "yz")
        short = Rotation("a", "bc", "bcyz")
        pair = Pair("1", "2", (short, long))
        self.assertEqual(render(long, "."), render(short, "."))
        self.assertEqual(render(long, "?"), render(short, "?"))
        words: dict[str, tuple[str, ...]] = {
            "1": ("abc", "bc", "yz"),
            "2": ("bc", "abc", "yz"),
        }
        self.assertEqual(pair.valid(words), (long,))
        words["2"] = ("bcabc", "yz")
        self.assertFalse(pair.valid(words))
        words["1"] = ("a", "bc", "bc", "yz")
        words["2"] = ("bc", "a", "bc", "yz")
        self.assertEqual(pair.valid(words), pair.options)

    def test_roles(self) -> None:
        """Reuse the positions for two spellings never exchanged together."""
        e = Evidence.learn(
            (
                Rotation("abc", "x", "yz"),
                Rotation("abc", "y", "yz"),
                Rotation("de", "x", "yz"),
                Rotation("de", "bc", "yz"),
            )
        )
        cut = Rotation("abc", "bc", "yz")
        selection = e.select((Rotation("a", "bc", "bcyz"), cut))
        self.assertEqual(selection["roles"], (cut,))
        self.assertFalse(selection["seen"])
        self.assertFalse(e.write("abcbcyz.")["seen"])
        self.assertEqual(e.write("abcbcyz.")["cycle"], "bcabcyz?")
        self.assertEqual(e.write("bcabcyz?")["roles"], "abcbcyz.")
        self.assertEqual(e.infer("zzbcyz.")["second"], "bczzyz?")
        self.assertEqual(e.infer("zzabcyz?")["second"], "abczzyz.")
        self.assertFalse(e.infer("zzbcyz.")["opposite"])

    def test_reciprocal(self) -> None:
        """An available longer cut on the return trip prevents a cycle."""
        e = Evidence.learn(
            Rotation(a, h, "mqr") for a in ("x", "xp") for h in ("y", "z")
        )
        forward = e.write("xypqr.")
        self.assertEqual(forward["roles"], "yxpqr?")
        self.assertEqual(e.write("yxpqr?")["roles"], "xpyqr.")
        self.assertFalse(forward["cycle"])

    def test_exclude(self) -> None:
        """Both complete bodies disappear, even across terminal marks."""
        rows = (
            Rotation("x", "y", "pqr"),
            Rotation("x", "y", "qrs"),
            Rotation("xy", "p", "qr"),
            Rotation("yx", "p", "qr"),
            Rotation("z", "x", "abc"),
            Rotation("x", "z", "def"),
            Rotation("a", "b", "cde"),
        )
        key, held, e = next(exclusions(rows))
        self.assertEqual(key, ("x", "y"))
        self.assertEqual(held, rows[:2])
        self.assertEqual(set(e.counts), {("z", "x"), ("x", "z"), ("a", "b")})
        key, held, e = next(exclusions(rows, "."))
        self.assertEqual(key, ("x",))
        self.assertEqual(held, (*rows[:2], rows[5]))
        self.assertEqual(set(e.counts), {("a", "b")})
        key, held, e = next(exclusions(rows, "?"))
        self.assertEqual(key, ("y",))
        self.assertEqual(held, rows[:2])
        self.assertEqual(set(e.counts), {("z", "x"), ("x", "z"), ("a", "b")})

    def test_offers(self) -> None:
        """Keep misses on unreachable answers and separate declines from disagreements."""
        cases = [
            study.Trial("xyzab.", {"seen": "yxzab?"}, "1"),
            study.Trial("xyzab.", {"seen": ""}, "2"),
            study.Trial("xyzab.", {"seen": "yxzab?"}, "3"),
            study.Trial("xyzab.", {"seen": "yxzab?"}, "4"),
        ]
        answers = {
            "1": Reference.answer(("y", "xzab", "?")),
            "2": Reference.answer(("q", "xzab", "?")),
            "3": Reference("-", "-"),
            "4": Reference("*", "*"),
        }
        with (
            TemporaryDirectory() as directory,
            patch.object(study, "load", return_value=answers),
        ):
            out = Path(directory)
            study.writing_table(out, {("panel", "tatoeba", "."): cases})
            with (out / "writing.tsv").open(encoding="ascii") as data:
                result = next(csv.DictReader(data, delimiter="\t"))
        self.assertEqual((result["n"], result["offered"]), ("4", "3"))
        self.assertEqual((result["agreed"], result["agreed_offered"]), ("2", "1"))
        self.assertEqual((result["reachable"], result["exact"]), ("1", "1"))
        self.assertEqual((result["declined"], result["declined_offered"]), ("1", "1"))

    def test_length(self) -> None:
        """The length control retains a wrong-role intrusion of the expected size."""
        e = Evidence.learn(
            Rotation(a, h, "xy") for a in ("i", "ab") for h in ("zz", "ww")
        )
        short = checks.rules("vizzxy.", e)
        self.assertEqual(short["either"], "ivzzxy?")
        self.assertEqual(short["length"], "zzvixy?")
        long = checks.rules("vabzzxy.", e)
        self.assertEqual(long["length"], "abvzzxy?")
        self.assertEqual(long["second"], "zzvabxy?")

    def test_substring(self) -> None:
        """Excise a match across Collections even in the second order alone."""
        rows = (
            Rotation("ab", "cd", "xyz"),
            Rotation("a", "d", "xyz"),
            Rotation("ab", "gh", "xyz"),
        )
        self.assertEqual(
            set(checks.remove_substring(rows, "da").counts), {("ab", "gh")}
        )
        self.assertFalse(checks.remove_substring(rows, "yz").counts)
