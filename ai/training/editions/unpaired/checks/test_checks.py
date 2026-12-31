# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise recoding, duplicate ties, bounded overlap and exact endings."""

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.editions.discover.trace import Rule
from ai.training.editions.unpaired.checks import margins, origins, replay, scores
from ai.training.editions.unpaired.checks.opaque import Names, ordered
from ai.training.editions.unpaired.checks.overlap import (
    Screens,
    earlier_hits,
    novel,
    project,
)
from ai.training.editions.unpaired.checks.rekey import witnesses


class BlindChecks(unittest.TestCase):
    """Vary symbols and ordering, then recover the exact text and positions."""

    def test_names(self) -> None:
        """Keep the two lexical tests, tab fields and the missing prefix."""
        row = "lamb , lamb's 3 two-three ! rôle\tlamb\n"
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "text"
            src.write_text(row, encoding="utf-8")
            names = Names.read(src)
            src.write_text("qqaaaa\n", encoding="utf-8")
            self.assertNotEqual(Names.read(src).encode["qqaaaa"], "qqaaaa")
        for word, code in names.encode.items():
            self.assertNotEqual(word, code)
            self.assertEqual(word.isalpha(), code.isalpha())
            self.assertEqual(word[0].isalnum(), code[0].isalnum())
        self.assertEqual(names.transform(names.transform(row), restore=True), row)
        blank = "lamb\t\n"
        self.assertEqual(names.transform(names.transform(blank), restore=True), blank)
        result = "4\t" + names.encode["lamb"] + " [End]\n"
        self.assertEqual(
            names.transform(result, restore=True, skip=1), "4\tlamb [End]\n"
        )
        a = ordered(names.encode, "x")
        b = ordered(names.encode, "y")
        self.assertCountEqual(a, b)
        self.assertNotEqual(a, b)

    def test_witnesses(self) -> None:
        """Require matching indices and preserve repeated strings."""
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "a.tsv").write_text("u\tv\nu\tv\n", encoding="utf-8")
            (folder / "a.rows").write_text("0\t1\t0 0\n1\t0\t0 0\n", encoding="ascii")
            ids = folder / "a.ids"
            ids.write_text("0\t1\n1\t0\n", encoding="ascii")
            self.assertEqual(witnesses(folder, "a"), {"u\tv\n0 0\n": 2})
            ids.write_text("0\t0\n1\t1\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "indices"):
                witnesses(folder, "a")

    def test_paired_margins(self) -> None:
        """Reject both broken inventories and unchanged associations."""
        truth = Counter([("a .", "x"), ("a !", "y"), ("b", "z")])
        changed = Counter([("a .", "y"), ("a !", "z"), ("b", "x")])
        self.assertEqual(margins.frequencies(truth)[0]["a"], 2)
        all_true = (
            "first",
            "second",
            "oracle",
            "verified",
            "source",
            "target",
            "quota",
            "equalfirst",
            "equalsecond",
        )
        samples = dict.fromkeys(all_true, truth)
        samples.update(shuffle=changed, nearby=changed, random=changed)
        margins.controls(samples, truth)
        samples["shuffle"] = truth
        with self.assertRaisesRegex(ValueError, "Retained"):
            margins.controls(samples, truth)
        samples["shuffle"] = Counter([("a .", "y")])
        with self.assertRaisesRegex(ValueError, "inventories"):
            margins.controls(samples, truth)


class OriginChecks(unittest.TestCase):
    """Verify the evidence needed by the recursive passage comparison."""

    def test_edges(self) -> None:
        """Check both orientations of gaps at Start, internally and at End."""
        self.assertEqual(
            origins.edges(("a", "b", "c"), ("d", "e"), ()),
            {("a", "d"), ("b", "e"), ("b", "d"), ("c", "e")},
        )
        x, y = ("a", "u", "b", "c"), ("v", "u", "b", "d")
        self.assertEqual(origins.edges(x, y, ((1, 1),)), {("a", "v"), ("c", "d")})
        self.assertEqual(origins.edges(("a", "a"), ("b", "b"), ()), {("a", "b")})

    def test_tied_words(self) -> None:
        """Never resolve ties by row order. Preserve earlier links."""
        scores_by_word = {
            ("a", "v"): Fraction(1, 3),
            ("a", "w"): Fraction(2, 6),
            ("b", "v"): Fraction(1, 2),
            ("c", "x"): Fraction(1, 4),
            ("d", "x"): Fraction(1, 4),
        }
        self.assertEqual(origins.strongest(scores_by_word, set()), {("b", "v")})
        self.assertEqual(
            origins.strongest(scores_by_word, {("e", "v")}), {("e", "v"), ("a", "w")}
        )

    def test_duplicate_support(self) -> None:
        """Give two occurrences in one pair just one vote and verify positions."""
        left: list[tuple[str, ...]] = [("a", "old", "b", "old", "c"), ("x", "old", "y")]
        right: list[tuple[str, ...]] = [
            ("a", "new", "b", "new", "c"),
            ("x", "new", "y"),
        ]
        data = origins.Columns.prepare(left + [("z",)] * 126, right + [("z",)] * 126)
        rule = Rule("literal", set(), data.value, 0)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "paths"
            path.write_text("0 0 0 0 2 2 4 4\n1 1 0 0 2 2\n", encoding="ascii")
            self.assertEqual(
                data.reconstruct(rule, path),
                ({0: 0, 1: 1}, 5, {("old", "new"): Fraction(1, 2)}),
            )
            path.write_text("0 0 0 0 2 2\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "selected path"):
                data.reconstruct(rule, path)

    def test_all_competitors(self) -> None:
        """Require reciprocal choices, distinct narrow spellings and signed order."""
        left: list[tuple[str, ...]] = [
            ("a", "b"),
            ("c", "d"),
            ("e", "f"),
            ("g", "g"),
            ("j", "k"),
            ("m", "n"),
        ]
        right: list[tuple[str, ...]] = [
            ("a", "b"),
            ("c", "d"),
            ("c", "d"),
            ("g", "g"),
            ("k", "j"),
            ("s", "t"),
            ("e", "f"),
        ]
        data = origins.Columns.prepare(
            left + [("word",)] * 122, right + [("word",)] * 121
        )
        with TemporaryDirectory() as tmp:
            exe = origins.compile_contest(Path(tmp))
            sample, offered, efforts = origins.contest(
                exe, data, set(), {0: 0, 2: 6}, stride=1
            )
            self.assertEqual((sample, offered), (256, 4))
            self.assertGreater(efforts, 256 * 128)
            _, offered, _ = origins.contest(
                exe, data, {("m", "s"), ("n", "t")}, {0: 0, 2: 6, 5: 5}, stride=1
            )
            self.assertEqual(offered, 6)
            # Each comparison admits two paths of equal weight. Only the
            # second winner uses distinct spellings under the positional tie.
            tied = origins.Columns.prepare(
                [("u", "u", "w", "v"), ("p", "q", "r", "r")] + [("z",)] * 126,
                [("w", "v", "u", "u"), ("r", "r", "p", "q")] + [("z",)] * 126,
            )
            _, offered, _ = origins.contest(exe, tied, set(), {1: 1}, stride=1)
            self.assertEqual(offered, 2)


class NoveltyChecks(unittest.TestCase):
    """Use short texts for which the available and hidden tokens are explicit."""

    def test_boundaries(self) -> None:
        """Do not cross rows. Allow a shorter target within a long source."""
        rows = [("a", ".", "b"), ("x-y", "c")]
        queries: set[tuple[str, ...]] = {("a", "b"), ("b", "c"), ("c",), ("b", "x-y")}
        self.assertEqual(
            earlier_hits(queries, project(rows, letters=True)), {("a", "b"), ("c",)}
        )
        self.assertEqual(earlier_hits(queries, project(rows, letters=False)), {("c",)})

    def test_prefix(self) -> None:
        """Exclude a literal six only after all six positions were supplied."""
        s = tuple("abcdef")
        self.assertFalse(novel(s, s, set())[0])
        self.assertFalse(novel((), s, {s})[0])
        self.assertEqual(novel((), s + s, set()), (True,) * 6 + (False,) * 7)
        self.assertTrue(novel((), ("a",) * 7, set())[1])

    def test_exact_through_end(self) -> None:
        """Distinguish one new six from an ending containing only new sixes."""
        x, y = tuple("abcdef"), tuple("abcdefghijkl")
        empty = Screens(set(), set(), set(), set())
        r = scores.Passage(
            "A", x, y, clear=True, literal=True, novel=novel(x, y, set())
        )
        start, whole = scores.trials(r, 0, empty)
        self.assertNotIn("start_hard", start.panels)
        self.assertIn("start_unseen", whole.panels)
        self.assertNotIn("start_strict", whole.panels)
        six, ending = scores.trials(r, 6, empty)
        self.assertIn("hard", six.panels)
        self.assertIn("k6_strict", ending.panels)
        self.assertEqual(ending.expected, (*six.expected, "[End]"))
        empty.dev.add(y[6:])
        six, ending = scores.trials(r, 6, empty)
        self.assertIn("hard", six.panels)
        self.assertNotIn("strict_six", six.panels)
        self.assertNotIn("k6_unseen", ending.panels)

    def test_stop(self) -> None:
        """Reject clipped, malformed and impossible exact outputs."""
        scores.validate(("[End]",), 0)
        scores.validate(tuple("abcdef"), 1)
        for answer, k in (
            ((), 1),
            (tuple("abcdef"), 0),
            (("a",), 6),
            (("[End]", "w"), 3),
            (tuple("abcdefg"), 4),
        ):
            with self.assertRaisesRegex(ValueError, "opening"):
                scores.validate(answer, k)
        with self.assertRaisesRegex(ValueError, "unavailable"):
            scores.Count().add(("a",), ("a",), ("a",), missing=True, main_missing=False)

    def test_missing_words(self) -> None:
        """Separate vocabulary exclusions from differences given both inventories."""
        count = scores.Count()
        x, y = ("held",), ("kept",)
        count.add(x, x, y, missing=True, main_missing=False)
        count.add(y, x, y, missing=False, main_missing=True)
        count.add(x, x, y, missing=False, main_missing=False)
        self.assertEqual(count.official(), (3, 1, 3, 2, 1))
        self.assertEqual(
            (count.available, count.blocked_gains, count.blocked_losses), (1, 1, 1)
        )

    def test_hidden_prefix(self) -> None:
        """Reject a request exposing a single extra word even if the key is intact."""
        r = scores.Passage(
            "A", ("cat",), ("dog",), clear=True, literal=True, novel=(False, False)
        )
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "positions.tsv").write_text(
                "0\t0\t1\t0\n0\t1\t1\t0\n", encoding="ascii"
            )
            requests = root / "requests.tsv"
            requests.write_text("cat\t\ncat\tdog\n", encoding="utf-8")
            self.assertEqual(list(scores.questions([r], root)), [(r, 0), (r, 1)])
            requests.write_text("cat\tdog\ncat\tdog\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "prompt"):
                list(scores.questions([r], root))

    def test_supplement(self) -> None:
        """Select complete successes, excluding repeats, short endings and missing End."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issued = root / "issued"
            with (
                (root / "evaluation.tsv").open("w", encoding="utf-8") as refs,
                (root / "positions.tsv").open("w", encoding="ascii") as keys,
                issued.open("w", encoding="utf-8") as out,
            ):
                print(*replay.HEADER, sep="\t", file=out)
                for i, (target, k, end) in enumerate(
                    (
                        ("a b", 0, " [End]"),
                        ("a a", 0, " [End]"),
                        ("a b", 0, ""),
                        ("a b c d e f g h", 6, " [End]"),
                        ("a b c d e f g h i j k l", 6, " [End]"),
                    )
                ):
                    print(i, "X", 1, 1, "cat", target, sep="\t", file=refs)
                    print(i, k, 1, 1, sep="\t", file=keys)
                    output = " ".join(target.split()[k:]) + end
                    print(
                        k,
                        0,
                        0,
                        0,
                        1,
                        1,
                        *([output] * len(replay.METHODS)),
                        sep="\t",
                        file=out,
                    )
            self.assertEqual(replay.successes(root, issued), {0, 4})

    def test_controls(self) -> None:
        """Require exact agreement of the methods that never need the association."""
        line = (
            "\t".join(["0"] * len(replay.FIELDS) + ["[End]"] * len(replay.METHODS))
            + "\n"
        )
        lines = [line] * len(scores.CONDITIONS)
        self.assertEqual(
            scores.responses(tuple(lines), 0)[("second", "strong")], ("[End]",)
        )
        lines[scores.CONDITIONS.index("shuffle")] = (
            line.removesuffix("[End]\n") + "word [End]\n"
        )
        with self.assertRaisesRegex(ValueError, "unpaired"):
            scores.responses(tuple(lines), 0)
