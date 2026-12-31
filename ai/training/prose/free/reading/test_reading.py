"""Small tests of the draw, counterfactual changes, concealment and scoring."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
import unittest
from array import array
from collections import Counter

from ai.training.prose.free.reading.checks import Display
from ai.training.prose.free.reading.design import (
    Panel,
    Trial,
    common,
    eligible,
    intervention,
    opportunities,
)
from ai.training.prose.free.reading.material import (
    FIRST,
    LAST,
    WIDTH,
    Answer,
    Corpus,
    Placement,
    address,
)
from ai.training.prose.free.reading.measure import Tables, interactions, measures
from ai.training.prose.free.reading.packets import Book, arrange
from ai.training.prose.free.reading.ratings import check_fixed, parse, recover
from ai.training.prose.free.sample import Opening


class Boundaries(unittest.TestCase):
    """Check whether a stop is visible and whether both sites survive display."""

    def test_context(self) -> None:
        """Show all supplied paragraphs and hide subsequent positions."""
        corpus = Corpus.__new__(Corpus)
        corpus.words = memoryview(
            array("I", [0, 0, 11, 12, 0, 13, 14, 15, 16, 0, 21, 22, 0])
        )
        corpus.starts = memoryview(array("I", [2, 5, 10, 13]))
        corpus.pages = memoryview(array("I", [0, 0, 1]))
        q = Opening(3, 0, 1, 2)
        self.assertEqual(corpus.opening(q), (11, 12, 0, 13, 14))
        self.assertEqual(corpus.suffix(q), (13, 14))
        self.assertEqual(corpus.author(q), Answer((15, 16), "End"))
        self.assertEqual(corpus.opening(Opening(6, 1, 2, 1)), (21,))
        self.assertEqual(corpus.author(Opening(7, 1, 2, 2)), Answer((), "End"))
        self.assertEqual(list(opportunities(corpus, 0, {(14, 2): []})), [(q, [])])
        with self.assertRaisesRegex(ValueError, "Invalid cut"):
            corpus.cut(Opening(4, 0, 1, 2))

    def test_last_position(self) -> None:
        """A deliberate stop occupies a position after the last real token."""
        six = tuple(range(1, 7))
        first = Answer(six, "End")
        second = Answer((*six, 7), "End")
        self.assertEqual(first.at(6), Answer(six, "limit"))
        self.assertEqual(first.at(7), first)
        self.assertTrue(eligible("late", first, second))
        self.assertFalse(eligible("early", first, second))
        self.assertFalse(eligible("late", first, first))
        shortened = Answer(six[:-1], "End")
        self.assertTrue(eligible("early", first, shortened))
        self.assertFalse(eligible("late", first, shortened))
        self.assertTrue(eligible("early", shortened, Answer(six[:-1], "abstain")))
        self.assertEqual(common((1, 2, 3), (9, 2, 3)), 2)

    def test_clipping(self) -> None:
        """A hidden token or a span crossing an omission disqualifies an edit."""
        n = WIDTH + 111
        self.assertEqual(address(WIDTH, FIRST, 5), FIRST)
        self.assertEqual(address(n, FIRST - 2, 2), FIRST - 2)
        self.assertIsNone(address(n, FIRST - 1, 2))
        self.assertIsNone(address(n, n - LAST - 1, 2))
        self.assertEqual(address(n, n - LAST, 2), FIRST + 1)
        self.assertEqual(address(n, n - 1, 1), WIDTH)

    def test_cross(self) -> None:
        """Swap only the earlier and later recorded pair of words."""
        x, y = (2, 3), (8, 9)
        original = Answer((4, *x, 6, *x), "End")
        variants = intervention(
            original, (1, *x, 4, *x), Placement(1, 1, y, unique=False)
        )
        for method, (given, a) in variants.items():
            self.assertEqual(given, (1, *(x if method[0] == "X" else y), 4, *x))
            self.assertEqual(a.words, (4, *(x if method[1] == "X" else y), 6, *x))
            self.assertEqual(a.stop, "End")


class Reading(unittest.TestCase):
    """Check packet isolation, exact row binding and joint acceptance."""

    def test_assignment(self) -> None:
        """Even shared answers and contexts cannot show related items together."""
        pages = {
            Display(f"opening {i // 4}", f"answer {i}", "open"): {i // 6}
            for i in range(250)
        }
        pages[Display("opening 1", "double", "open")] = {1, 5}
        packets = arrange(pages, 0)
        self.assertEqual(arrange(dict(reversed(list(pages.items()))), 0), packets)
        counter: Counter[Display] = Counter()
        for p in packets:
            self.assertEqual(len(p.views), len({v.context for v in p.views}))
            seen = [page for v in p.views if v in pages for page in pages[v]]
            self.assertEqual(len(seen), len(set(seen)))
            counter.update(v for v in p.views if v in pages)
        self.assertEqual(counter, Counter(pages.keys()))

    def test_archive(self) -> None:
        """Bind records to order and retain each deliberate check separately."""
        v = Display("opening", "candidate", "open")
        packets = [*arrange({v: {1}}, 0), *arrange({v: {1}}, 1)]
        book = Book([], {("open", 1, "reply", 6): v}, packets)
        lines = [f"assignment\t{book.digest()}"]
        for code, packet in zip(("22U0", "22S0"), packets, strict=True):
            grades = " ".join(code for _ in packet.views)
            lines.append(f"{packet.name}\t{packet.digest()}\t{grades}")
        data = "\n".join(lines)
        paired = recover(book, data)
        self.assertEqual(paired.judgments, {v: ("22U0", "22S0")})
        self.assertEqual(len(paired.checks), 10)
        with self.assertRaisesRegex(ValueError, "packet mismatch"):
            recover(book, data.replace(packets[0].digest(), "wrong"))
        self.assertEqual(parse("1\t22S0\n2\t12U1\n", 2), ["22S0", "12U1"])
        with self.assertRaisesRegex(ValueError, "row 2"):
            parse("1\t22S0\n3\t22S0", 2)
        with self.assertRaisesRegex(ValueError, "row 1"):
            parse("1\t22M0", 1)

    def test_counts(self) -> None:
        """Distinguish a fluent addition from an entailed one, and End from silence."""
        reply = Answer((3, 4), "End")
        result = measures(reply, ("22U0", "22S0"))
        self.assertTrue(result["specific"])
        self.assertFalse(result["supported"])
        self.assertTrue(measures(reply, ("22S0", "22S0"))["supported"])
        for bad in ("12S0", "20S0", "22C0", "22S1"):
            result = measures(reply, ("22S0", bad))
            self.assertFalse(result["usable"])
            self.assertTrue(result["either"])
        bare = measures(Answer((), "End"), ("21N0", "21N0"))
        self.assertTrue(bare["usable"])
        self.assertFalse(bare["specific"])
        self.assertFalse(
            measures(Answer((3, 4), "abstain"), ("22S0", "22S0"))["usable"]
        )

    def test_fixed(self) -> None:
        """Only flow is subjective for an immediate deliberate End."""
        empty = Display("the end .", "", "end")
        for grade in ("01N0", "11N0", "21N0"):
            check_fixed(grade, empty, 1)
        check_fixed("00N0", Display("the", "", "open"), 2)
        with self.assertRaisesRegex(ValueError, "row 1"):
            check_fixed("22S0", empty, 1)
        with self.assertRaisesRegex(ValueError, "row 2"):
            check_fixed("21N0", Display("the", "", "open"), 2)

    def test_reciprocal(self) -> None:
        """Either side alone can favor a spelling while the contrast cancels."""
        reply = Answer((3, 4), "End")
        forms = intervention(reply, (3, 1), Placement(0, 0, (5,), unique=True))
        trial = Trial(Opening(3, 0, 1, 2), forms, clean=True, unique=True)
        panel = Panel("cross", 1, 1, 1, [trial])
        for accepted, total in (
            ({"XX", "YY"}, 2),
            ({"XX", "YX"}, 0),
            ({"XY", "YX"}, -2),
        ):
            out = Tables()
            values = {}
            for arm in forms:
                mark = "22U0" if arm in accepted else "20U0"
                for w in (6, 36):
                    values[("cross", 3, arm, w)] = measures(reply, (mark, mark))
            interactions(out, panel, values)
            records = [
                dict(zip(out.headers["interaction"], row.split("\t"), strict=True))
                for row in out.rows["interaction"]
            ]
            matches = [
                r
                for r in records
                if r["measure"] == "specific" and r["subset"] == "all"
            ]
            self.assertEqual([int(r["sum"]) for r in matches], [total, total])
