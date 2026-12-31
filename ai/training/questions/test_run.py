"""Check movement, letter changes, return positions and review boundaries."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import override
from unittest.mock import patch

from ai.training.questions.audit import Lookup, beginning, reachable
from ai.training.questions.conditions import (
    Condition,
    Restrictions,
    Span,
    count,
    learned,
)
from ai.training.questions.confirm import cut, moved
from ai.training.questions.discover import Frame, aligned
from ai.training.questions.families import Family, Triangle, align, links, triangles
from ai.training.questions.family import Places
from ai.training.questions.insertions import remove, replace, site
from ai.training.questions.interior import Extension, Interior
from ai.training.questions.omission import omitted
from ai.training.questions.order import third
from ai.training.questions.panel import Item, eligible, evaluate, fingerprint, read
from ai.training.questions.positions import Matrix
from ai.training.questions.reuse import contractions, expand
from ai.training.questions.run import (
    Edit,
    Observations,
    Transfer,
    letter_edit,
    reciprocal,
)
from ai.training.questions.scale import JointMatrix, segments
from ai.training.questions.score import Request, metrics, references
from ai.training.questions.sense import collect, display, order
from ai.training.questions.separate import (
    Discover,
)
from ai.training.questions.separate import (
    align as align_spelling,
)
from ai.training.questions.separate import (
    expand as restore_expansion,
)
from ai.training.questions.slots import choices, observe
from ai.training.questions.slots_score import ratings
from ai.training.questions.support import Evidence, rules, statements


class TestObservations(unittest.TestCase):
    """Supply invented Masses so that no English grammar is available."""

    @override
    def setUp(self) -> None:
        """Create row witnesses with two shared movers and one unrelated exchange."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        src = root / "full"
        src.mkdir()
        lines = [
            "lix\tzum\tzum\t\tvex",
            "lix\tsim\tsim\t\tvex",
            "lix\ttor\ttor\t\tvex",
            "pa\t\tzi\t\tyu yo",
            *(f"fro\tpek\tpek\t\t{w}" for w in ("ta", "te", "ti")),
            *(
                f"lix\t{w}ish\ttor\t{w}\tvex"
                for w in ("tub", "gub", "nab", "pab", "pex")
            ),
            *(f"lix\tdax\ttor\tdex\t{w}" for w in ("ta", "te", "ti")),
        ]
        (src / "alignments.tsv").write_text(
            "".join(f"{line}\t1\t2\n" for line in lines), encoding="utf-8"
        )
        (src / "frequencies.tsv").write_text(
            "lov\t9\t0\t3\nlovish\t5\t0\t0\n", encoding="utf-8"
        )
        (src / "starts.tsv").write_text("ra ki\t10\t7\n", encoding="utf-8")
        (src / "attached.tsv").write_text("'um\tzum\tvex\t3\t4\n", encoding="utf-8")
        (src / "expanded.tsv").write_text(
            "kat\ttor\ttor\tkot\t3\t4\n" * 3, encoding="utf-8"
        )
        with patch("ai.training.questions.run.WORK", root):
            self.book = Observations("full")

    def test_movement(self) -> None:
        """A single witness transfers with a second mover at the same opening."""
        rule = Transfer(self.book)
        self.assertEqual(self.book.mobile, {"sim", "zum", "tor"})
        self.assertEqual(self.book.frequent, {"pek"})
        self.assertEqual(
            rule.rewrite(("ra", "ki", "sim", "ta", ".")), ("sim", "ra", "ki", "ta", "?")
        )
        self.assertEqual(
            rule.rewrite(("sim", "ra", "ki", "ta", "?")), ("ra", "ki", "sim", "ta", ".")
        )
        self.assertEqual(rule.rewrite(("pek", "ra", "ti", "?")), ())

    def test_distal(self) -> None:
        """Only align distal sites after the initial Collection has moved."""
        questions = [
            (("zum", "a", "zum", "b", "y"), "1"),
            (("sim", "b", "c"), "2"),
            (("zi", "a", "b", "z"), "3"),
        ]
        statements = [
            (("a", "zum", "zum", "b", "x"), "4"),
            (("a", "sim", "c"), "5"),
            (("a", "b", "w"), "6"),
        ]
        with patch(
            "ai.training.questions.families.rows", side_effect=[questions, statements]
        ):
            moves, additions = align("full", self.book)
        self.assertEqual(moves, {("x", "y"): 1})
        self.assertEqual(additions, {("w", "z"): 1})

    def test_separate_word(self) -> None:
        """Unpack an extension and check a second insertion in the same position."""
        data = [
            (("lix", "zumi", "ru"), "1"),
            (("lix", "zum", "foo", "ru"), "2"),
        ]
        questions = [
            (("zum", "lix", "ru"), "3"),
            (("zum", "lix", "bar", "ru"), "4"),
        ]
        with patch(
            "ai.training.questions.separate.rows", side_effect=[data, data, questions]
        ):
            separate, other = align_spelling({"zum": "zumi"}, self.book.openings)
        self.assertEqual(separate, {"foo": {"zum": 1}})
        self.assertEqual(other, {"bar": {"zum": 1}})
        evidence = Discover({"zum"}, "foo", "bar")
        s = ("zum", "lix", "bar", "ru", "?")
        self.assertEqual(cut(s, self.book), 2)
        self.assertEqual(restore_expansion(s, self.book, evidence), ())
        self.assertEqual(
            restore_expansion(s, self.book, evidence, also_y=True), moved(s, 2)
        )
        self.assertEqual(
            restore_expansion(("zum", "lix", "foo", "ru", "?"), self.book, evidence),
            ("lix", "zum", "foo", "ru", "."),
        )

    def test_folder(self) -> None:
        """A separate directory can supply all observations, including starts."""
        book = Observations("invented", folder=self.book.folder)
        self.assertEqual(book.mobile, self.book.mobile)
        self.assertEqual(book.starts, self.book.starts)

    def test_insertions(self) -> None:
        """Expose a spelling, preserving the head of the run even inside an opening."""
        self.book.openings.add(("lix", "foo"))
        marks = {"foo", "bar"}
        s = ("tor", "lix", "foo", "bar", "dex", "pa", "?")
        self.assertEqual(site(s, self.book, marks), 2)
        self.assertEqual(site(s, self.book, marks, longest=True), 3)
        self.assertEqual(remove(s, 2, marks, once=True), 3)
        self.assertEqual(remove(s, 2, marks, once=False), 4)
        self.assertEqual(remove((*s[:4], "?"), 2, marks, once=False), 3)
        self.assertEqual(remove((*s[1:4], "."), 1, marks, once=False), 1)
        t = ("lix", "foo", "bar", "dax", "pa", ".")
        rule = Transfer(self.book)
        back = rule.rewrite(s[:2] + s[4:])
        forth = rule.rewrite(t[:1] + t[3:])
        self.assertEqual(replace(s, 2, 4, back, self.book), t)
        self.assertEqual(replace(t, 1, 3, forth, self.book), s)
        self.assertEqual(replace(s, 2, 4, (), self.book), ())
        self.assertEqual(replace(s, 2, 4, ("lom", *back[1:]), self.book), ())
        self.assertEqual(replace(t, 1, 3, ("rax", *forth[1:]), self.book), ())

    def test_exposed_short_tail(self) -> None:
        """Allow a one-word tail after removing an insertion from a longer opening."""
        self.book.openings.add(("pon", "tal"))
        data = [
            (("pon", "tal", "x", "end"), "1"),
            (("pon", "tal", "end"), "2"),
            (("pon", "tal", "y", "other"), "3"),
        ]
        with patch("ai.training.questions.support.rows", return_value=data):
            self.assertEqual(statements(self.book, {"x", "y"}), {"x": 1})

    def test_competing_observations(self) -> None:
        """Compare movement, spelling and insertions on independent evidence."""
        self.assertEqual(Evidence(1, 2, 3, 0, 1).part(), "one-in")
        self.assertEqual(Evidence(1, 2, 2, 0, 0).part(), "one-out")
        self.assertEqual(Evidence(1, 2, 3, 1, 1).part(), "one-out")
        self.assertFalse(Evidence(2, 4, 0, 1, 0).supported)
        self.assertTrue(Evidence(3, 4, 0, 0, 10).supported)
        self.assertFalse(Evidence(3, 4, 0, 0, 10).preferred)
        data = {
            "a": Evidence(3, 20, 0, 0, 7),
            "b": Evidence(1, 1, 3, 0, 0),
            "c": Evidence(3, 4, 0, 1, 3),
            "d": Evidence(2, 4, 1, 0, 0),
        }
        arms = rules({"a", "c"}, {"a"}, data)
        self.assertEqual(arms["guard_broad"], {"a"})
        self.assertEqual(arms["supported"], {"a", "b", "c"})
        self.assertEqual(arms["preferred"], {"a", "b", "d"})
        self.assertEqual(arms["combined"], {"a", "b"})
        self.assertEqual(arms["exclusive"], {"b"})

    def test_omission(self) -> None:
        """Remove only the occurrence at its known restored position."""
        s = ("lix", "foo", "zum", "foo", ".")
        t = ("zum", "lix", "foo", "foo", "?")
        self.assertEqual(omitted(s, t, 1), ("zum", "lix", "foo", "?"))
        self.assertEqual(omitted(t, s, 2), ("lix", "zum", "foo", "."))
        with self.assertRaises(ValueError):
            omitted(s, t, 2)

    def test_both_sides(self) -> None:
        """Consider a Mass in isolation and on either side of the returning word."""
        data = [
            (("lix", "zum", "zo", "t"), "1"),
            (("lix", "pi", "tor", "t"), "2"),
            (("lix", "bo", "t"), "3"),
        ]
        with patch("ai.training.questions.slots.rows", return_value=data):
            hits = observe(self.book, {"zo", "pi", "bo"}, {"tor", "zum"})
        self.assertEqual(choices("zo", "zum", hits)["combined"], "base")
        self.assertEqual(choices("zo", "tor", hits)["combined"], "origin")
        self.assertEqual(choices("pi", "tor", hits)["combined"], "swap")
        self.assertEqual(choices("pi", "zum", hits)["combined"], "swap")
        self.assertEqual(choices("pi", "zum", hits)["local"], "base")
        self.assertEqual(choices("bo", "tor", hits)["combined"], "base")
        self.assertEqual(choices("bo", "tor", hits)["absent_pair"], "origin")
        row = {"a": "012", "b": "202", "combined": "swap"}
        self.assertEqual(ratings(row, "combined"), ("1", "0"))
        self.assertEqual(ratings(row, "origin"), ("2", "2"))

    def test_productive(self) -> None:
        """Transfer a deletion observed on five spellings to a sixth spelling."""
        rule = Transfer(self.book)
        self.assertEqual(self.book.suffixes, {"ish": "tor"})
        self.assertEqual(letter_edit("tipish", "tor", "tip"), Edit("ish", "tor", ""))
        self.assertIsNone(letter_edit("qix", "tor", "qox"))
        self.assertEqual(
            rule.rewrite(("lix", "lovish", "vex", ".")),
            ("tor", "lix", "lov", "vex", "?"),
        )
        self.assertEqual(
            rule.rewrite(("tor", "lix", "lov", "vex", "?")),
            ("lix", "lovish", "vex", "."),
        )
        self.assertEqual(
            rule.rewrite(("lix", "dax", "vex", ".")), ("tor", "lix", "dex", "vex", "?")
        )

    def test_reverse_check(self) -> None:
        """An apparent partner must also prefer the original Mass."""
        edits = Counter({Edit("ye", "hu", "yi"): 7, Edit("yo", "hu", "yi"): 8})
        self.assertEqual(
            reciprocal(edits, {"hu"}, mutual=True), {Edit("yo", "hu", "yi")}
        )
        self.assertEqual(len(reciprocal(edits, {"hu"}, mutual=False)), 2)

    def test_attached(self) -> None:
        """An attached ending can point to a newly independent mover."""
        rule = Transfer(self.book, extra="again")
        self.assertEqual(
            rule.rewrite(("ra'um", "vex", "ta", ".")), ("zum", "ra", "vex", "ta", "?")
        )
        self.assertEqual(
            rule.rewrite(("lix", "kat", "ta", ".")), ("tor", "lix", "kot", "ta", "?")
        )

    def test_nested(self) -> None:
        """A second, separated mover can carry farther than the first."""
        data = []
        for w in ("xa", "xb", "xc", "xd", "xe"):
            data.extend(
                [
                    (("ra", w, "zum", "vex"), "a"),
                    (("ra", w, "fi", "sim", "kal", "zum", "vex"), "b"),
                ]
            )
        rule = Transfer(self.book, extra="again")
        with patch("ai.training.questions.interior.rows", return_value=data):
            inside = Interior(rule)
        self.assertEqual(inside.signs, {"fi"})
        new = Extension(rule, inside, "inside")
        self.assertEqual(
            new.rewrite(("ra", "xu", "fi", "sim", "nu", "zum", "ti", ".")),
            ("zum", "ra", "xu", "fi", "sim", "nu", "ti", "?"),
        )

    def test_mover_columns(self) -> None:
        """Only the absent pair falls back to pooled observations."""
        q = ("zum", "a", "b", "?")
        matrix = JointMatrix([q], self.book)
        matrix.observe(("a", "c", "zum", "k"))
        matrix.observe(("a", "sim", "b"))
        self.assertEqual(matrix.acquired("a", "zum", "b", "peak"), Fraction(0))
        self.assertEqual(matrix.acquired("a", "zum", "b", "fallback"), Fraction(1))
        self.assertEqual(matrix.acquired("a", "zum", "b", "pooled"), Fraction(2))

    def test_separating(self) -> None:
        """Charging for the lost pair reverses a tie between two insertions."""
        q = ("z", "a", "b", "c", "?")
        table = Matrix([q], train=False)
        for pair in ["az", "zb", "bz", "zc", "ab"]:
            table.observe(tuple(pair))
        self.assertEqual(
            table.restore(q, self.book, "gained"), ("a", "z", "b", "c", ".")
        )
        self.assertEqual(table.restore(q, self.book, "peak"), ("a", "b", "z", "c", "."))


class TestWitnesses(unittest.TestCase):
    """Check contrast generation and independent scoring."""

    def test_matches(self) -> None:
        """Each pure insertion has just one witness, regardless of available cuts."""
        questions = [(("r", "a", "b", "c"), "2"), (("z", "a", "b", "c"), "4")]
        statements = [(("a", "b", "c"), "1"), (("a", "b", "z", "c"), "3")]
        with patch(
            "ai.training.questions.discover.rows", side_effect=[questions, statements]
        ):
            found = list(aligned("full"))
        self.assertEqual(sum(p == "1" and q == "2" for _, p, q in found), 1)
        self.assertIn((Frame(("a", "b"), "z", "z", "", ("c",)), "3", "4"), found)

    def test_extra_alignments(self) -> None:
        """Verify each ID and the shared left and right boundaries on the second pass."""
        data = [
            (("ra", "ex", "si"), "1"),
            (("ra", "ton", "ek", "si"), "2"),
            (("ra'on", "ek", "si"), "3"),
        ]
        with patch("ai.training.questions.reuse.rows", return_value=data):
            self.assertEqual(
                list(expand("full", {"to"})), [("ex", "ton", "to", "ek", "1", "2")]
            )
            self.assertEqual(
                list(contractions("full", {"ton"})), [("'on", "ton", "ek", "2", "3")]
            )

    def test_signed(self) -> None:
        """Use observed columns in both orientations without mutating them."""
        m = Matrix([("a", "b", "c", "?")], train=False)
        m.observe(("a", "b", "b"))
        m.observe(("a", "c", "b"))
        for _ in range(3):
            m.observe(("b", "a"))
        self.assertEqual(m.support("a", "b", "peak"), Fraction(1, 2))
        self.assertEqual(m.support("a", "b", "unsigned"), Fraction(1))
        self.assertEqual(m.support("a", "b", "signed"), Fraction(1, 3))
        self.assertEqual(m.index["a"]["b"], Counter({1: 1, 2: 2}))

    def test_overlap(self) -> None:
        """Distinguish containment from one-token edits and exact copies."""
        seen = Lookup()
        q = ("a", "b", "c")
        seen.add(q)
        seen.check(("d", "a", "b", "c", "e"))
        self.assertIn(q, seen.contained)
        self.assertNotIn(q, seen.near)
        seen.check(("a", "f", "c"))
        self.assertIn(q, seen.near)
        self.assertNotIn(q, seen.full)
        self.assertEqual(beginning(q, ("d", "a", "b", "c")), ("d", "a", "b"))

    def test_sources(self) -> None:
        """Keep case-folded words while respecting the punctuation boundaries."""
        self.assertTrue(eligible(("a", "b", "c-d", ".")))
        self.assertFalse(eligible(("a", ",", "b", "cd", "?")))
        found = segments("A B C ? x Y Z . One two , three . x y z ! tail .")
        self.assertEqual(list(found), [("x", "y", "z")])

    def test_strict_keys(self) -> None:
        """A missing second writer must never masquerade as agreement."""
        key = fingerprint(("la", "zi", "."))
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("ai.training.questions.score.HERE", Path(tmp)),
        ):
            target = Path(tmp) / "test.tsv"
            for data in (f"1\t{key}", f"1\t{key}\t?", f"1\t{key}\t", "1\t-\t-\t-"):
                target.write_text(data + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    references("test")
            target.write_text(f"1\t{key}\t-\n", encoding="utf-8")
            self.assertEqual(references("test"), {"1": (key, "-")})

    def test_reachable(self) -> None:
        """Exclude any return needing more than relocating one Mass."""
        case = {"source": "z a b c ?"}
        possible = fingerprint(("a", "b", "z", "c", "."))
        altered = fingerprint(("a", "b", "z", "d", "."))
        self.assertTrue(reachable(Request(case, possible, possible)))
        self.assertFalse(reachable(Request(case, altered, altered)))

    def test_apostrophe(self) -> None:
        """An attached mark in Brown must compare to the same mark in a reference."""
        key = fingerprint(("the", "visitors", "'", "hats", "."))
        self.assertTrue(Request({"again": "the visitors' hats ."}, key, key).matches())

    def test_review(self) -> None:
        """Require the correct ID and opposing mark, giving no credit for excluding."""
        row = {"uid": "1", "again": "x a b c ?"}
        item = Item("1", ("a", "b", "c", "."), "review", "group")
        valid = fingerprint(("x", "a", "b", "c", "?"))
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "review.tsv"
            source.write_text("1\tX a b c?\n", encoding="utf-8")
            self.assertEqual(read(source, [item]), {"1": valid})
            for bad in ("2\tX a b c?", "1\tX a b c."):
                source.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read(source, [item])
        good = Request(row, valid, valid)
        poor = Request(row, "-", "-")
        disagreement = Request(row, valid, "-")
        result = metrics([good, poor, disagreement], "again", {"1"})
        self.assertEqual(result["exact"], 1)
        self.assertEqual(result["agreed"], 1)
        self.assertEqual(result["false_offer"], 1)


class TestFamily(unittest.TestCase):
    """Check learned prefixes, movement of endings, position evidence and reading."""

    @override
    def setUp(self) -> None:
        """Require two distinct endings for each invented directed link."""
        self.witnesses = Counter(
            (x + f, y + f)
            for x, y in [("mu", "pi"), ("pi", "zo"), ("mu", "zo")]
            for f in ["", "re", "am" if x == "mu" else "bu"]
        )
        self.usage = Counter(
            p + f
            for p in ("mu", "pi", "zo")
            for f in ("", "am", "re", "bu")
            if p + f != "mubu"
        )
        self.family = Family(links(self.witnesses), self.usage)

    def test_triangle(self) -> None:
        """Transfer to an unpaired spelling without inventing its third member."""
        self.assertEqual(self.family.roots, Triangle("mu", "pi", "zo"))
        self.assertNotIn("am", self.family.direct)
        self.assertEqual(self.family.parts["piam"], ("pi", "am"))
        self.assertEqual(self.family.parts["zoam"], ("zo", "am"))
        self.assertNotIn("mubu", self.family.parts)
        self.assertIsNone(self.family.site(("x", "zoam", "pi")))
        self.assertEqual(self.family.site(("pi", "x")), 0)
        self.assertEqual(list(triangles(links(self.witnesses, bare=2))), [])
        with self.assertRaises(ValueError):
            Family({}, self.usage)

    def test_offsets(self) -> None:
        """Borrow positions seen only for different endings, with the correct End."""
        m = Places(self.family, train=False)
        for i in range(4):
            m.observe(("x", "pi", "q", str(i)), ".")
            m.observe(("x", "zo", "q", str(i)), "?")
            m.observe(("zo", "x", "z", str(i)), ".")
        self.assertEqual(m.strength("zoam", ".", "x", 1, "unsigned"), 4)
        self.assertEqual(m.strength("zoam", ".", "x", 1, "signed"), 0)
        answer = ("x", "zoam", "q", ".")
        self.assertTrue(m.change(answer, 1, "piam", "signed"))
        self.assertTrue(m.change(answer, 1, "piam", "other_endings"))
        self.assertFalse(m.change(answer, 1, "piam", "lexical"))
        self.assertFalse(m.change(answer, 1, "piam", "other_end"))

    def test_ties(self) -> None:
        """Retain the original if two equally one-sided anchors disagree."""
        m = Places(self.family, train=False)
        for i in range(3):
            m.observe(("x", "pi", str(i)), ".")
            m.observe((str(i), "zo", "y"), ".")
        answer = ("x", "zo", "y", ".")
        self.assertFalse(m.change(answer, 1, "pi", "signed"))
        m.observe(("x", "pi", "j"), ".")
        self.assertTrue(m.change(answer, 1, "pi", "signed"))

    def test_first_origin(self) -> None:
        """Reject a later word that owes most of its apparent support to the first."""
        rows = [Span("pi", ("x", "x", "y", str(i))) for i in range(9)]
        rows.extend(Span("zo", ("y", str(i))) for i in range(4))
        self.assertEqual(count(rows, set())["x"]["pi"], 9)
        first, second = learned(rows, "pi")
        self.assertEqual(first.anchors, {"x", "y"})
        self.assertEqual(second.anchors, {"x"})
        self.assertFalse(first.required)
        self.assertTrue(second.required)
        self.assertEqual(second.yes_present, 9)
        self.assertEqual(second.no_present, 0)
        self.assertFalse(Condition({"x"}, 10, 5, 10, 3).required)
        self.assertFalse(Condition({"x"}, 10, 6, 10, 5).required)

    def test_anchor_side(self) -> None:
        """Move only one word across the anchor and require the decision to change."""
        left = [Span("zo", ("x",))] * 5 + [Span("mu", ()), Span("pi", ())]
        with patch(
            "ai.training.questions.conditions.contexts", return_value=(left, [])
        ):
            rules = Restrictions(self.family)
        before = ("a", "zo", "x", ".")
        after = ("a", "x", "zo", ".")
        a = rules.choices(("h", "a", "zo", "x", "?"), before, ("a", "pi", "x", "."))
        b = rules.choices(("h", "a", "x", "zo", "?"), after, ("a", "x", "pi", "."))
        self.assertEqual(a["realigned"], ("a", "pi", "x", "."))
        self.assertEqual(b["realigned"], after)
        self.assertEqual(b["head"], ("a", "x", "pi", "."))

    def test_alternative_orders(self) -> None:
        """Compare only placements of a single repeated identity across two rows."""
        a = ("lix", "zum", "fo", "ba", ".")
        b = ("lix", "fo", "zum", "ba", ".")
        c = ("lix", "fo", "ba", "zum", ".")
        self.assertEqual(third(a, b, "zum"), c)
        self.assertEqual(third(a, c, "zum"), ())
        self.assertEqual(third(a, ("lix", "fu", "zum", "ba", "."), "zum"), ())
        self.assertEqual(third(("zum", *a), ("zum", *b), "zum"), ())

    def test_blind_id(self) -> None:
        """Mix sources anonymously and recover the original IDs for scoring."""
        one = Item("pair-abc", ("X", "y", "z", "?"), "writer", "012")
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("ai.training.questions.panel.HERE", Path(tmp)),
            patch("ai.training.questions.panel.WORK", Path(tmp)),
        ):
            evaluate("repeat", [one], collect=False, blind_ids=True)
            sheet = (Path(tmp) / "repeat-0.tsv").read_text(encoding="utf-8")
            visible, prompt = sheet.strip().split("\t")
            self.assertNotEqual(visible, one.uid)
            self.assertEqual(prompt, "X y z ?")
            for r in "ab":
                (Path(tmp) / f"repeat-0-{r}.tsv").write_text(
                    f"{visible}\tY x z .\n", encoding="utf-8"
                )
            evaluate("repeat", [one], collect=True, blind_ids=True)
            uid, a, b = (
                (Path(tmp) / "repeat.tsv")
                .read_text(encoding="utf-8")
                .strip()
                .split("\t")
            )
            self.assertEqual(uid, one.uid)
            self.assertEqual(a, b)

    def test_ratings(self) -> None:
        """Reverse the presentation order before comparing the two judges."""
        choices = {"base": "k", "swap": "r", "origin": "q"}
        row = {"uid": "10", "source": "z", **choices}
        ratings = {"base": "2", "swap": "0", "origin": "1"}
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("ai.training.questions.sense.HERE", Path(tmp)),
            patch("ai.training.questions.sense.WORK", Path(tmp)),
        ):
            display([row])
            for reader in "ab":
                keys = order(row, reader)
                path = Path(tmp) / f"sense-{reader}0.tsv"
                uid, src, *opts = path.read_text(encoding="utf-8").strip().split("\t")
                self.assertEqual(src, "z")
                self.assertEqual(opts, [row[k] for k in keys])
                out = Path(tmp) / f"sense-{reader}0-ratings.tsv"
                out.write_text(
                    uid + "\t" + "".join(ratings[k] for k in keys) + "\n",
                    encoding="utf-8",
                )
            collect([row])
        self.assertEqual(row["a"], "201")
        self.assertEqual(row["b"], "201")
