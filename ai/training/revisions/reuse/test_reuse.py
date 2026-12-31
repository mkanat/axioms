# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise alignment and re-use without requiring any corpus files."""

from __future__ import annotations

import gzip
import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.revisions.reuse.audit import recover
from ai.training.revisions.reuse.background import Others, Pair, partition
from ai.training.revisions.reuse.choices import First, Local, trial, whole
from ai.training.revisions.reuse.depth import alignment, twice
from ai.training.revisions.reuse.exchange import (
    Passage,
    changes,
    columns,
    shared,
    tokens,
)
from ai.training.revisions.reuse.issue import (
    Article,
    blind,
    decode,
    learning,
    ordered,
    submit,
    verified,
    write,
)
from ai.training.revisions.reuse.measure import Match, versions
from ai.training.revisions.reuse.reading import prepare
from ai.training.revisions.reuse.reveal import Outcome
from ai.training.revisions.reuse.rules import common, draft
from ai.training.revisions.reuse.writer import History, Matrix, rewrite


def pair(s: str, t: str) -> Passage:
    """Supply the same sequence of exact Masses as the offline reader."""
    return Passage(tokens(s), tokens(t))


SOURCE = pair("Town outside Mira has two gates", "Town outside Mina has two gates")


class Anchors(unittest.TestCase):
    """Find changed intervals using only the positions of repeated Masses."""

    def test_swap(self) -> None:
        """Swapping the supplied versions reverses every exchange, even near an edge."""
        examples = [w for n in range(1, 6) for w in product("ab", repeat=n)]
        for a, b in product(examples, repeat=2):
            observed = list(changes(Passage(a, b)))
            reversed_set = {(c.j, c.i, c.y, c.x) for c in changes(Passage(b, a))}
            self.assertEqual(set(observed), reversed_set)
            self.assertEqual(
                set(observed), {(x.i, x.j, x.x, x.y) for x in recover(Passage(a, b))}
            )
            for c in observed:
                self.assertEqual(a[c.i : c.i + len(c.x)], c.x)
                self.assertEqual(b[c.j : c.j + len(c.y)], c.y)

    def test_widths(self) -> None:
        """Reject introductions, deletions and isolated substitutions lacking flanks."""
        self.assertFalse(list(changes(pair("X", "Y"))))
        self.assertFalse(list(changes(pair("a b c d", "a b X c d"))))
        self.assertFalse(list(changes(pair("a b X c d", "a b c d"))))
        self.assertFalse(list(changes(pair("A B a b c d e f C D", "A B Z C D"))))
        self.assertEqual(
            list(changes(pair("New-Town became home", "New Town became home"))),
            [(0, 0, ("New-Town",), ("New", "Town"))],
        )
        self.assertEqual(
            list(changes(pair("Now in blue", "Now in bright red"))),
            [(2, 2, ("blue",), ("bright", "red"))],
        )

    def test_letters(self) -> None:
        """Do not use an identical middle character twice."""
        self.assertEqual(common("Mira", "Mina"), 3)
        self.assertEqual(common("abc", "abc"), 3)
        self.assertEqual(common("aa", "aaa"), 2)

    def test_either_polarity(self) -> None:
        """A reflected sentence has the same distances to neighbors and opposite signs."""
        u = columns(tokens("a b c X d e f"), 3, 1)
        v = columns(tokens("f e d Y c b a"), 3, 1)
        positions = shared(u, v)
        self.assertEqual(
            (positions.same, positions.flipped, positions.unsigned), (2, 6, 8)
        )
        tab = Matrix(("X",))
        tab.observe(tokens("a b c X d e f"))
        checked = tab.scores(v)
        self.assertEqual(checked.same, tab.support(v))
        self.assertEqual((checked.same, checked.reflected, checked.unsigned), (2, 6, 8))

    def test_anchors_do_not_overlap(self) -> None:
        """Exhaust all pair orders to verify the six-paragraph acceptance condition."""
        for q in permutations(range(6)):
            expected = any(
                q[j] >= q[i] + 3 and j >= i + 3 for i, j in product(range(6), repeat=2)
            )
            self.assertEqual(expected, twice(list(enumerate(q))))
        old = [tokens("first"), tokens("heading"), tokens("a b c d e f g")]
        new = [tokens("first"), tokens("a b c d e f g"), tokens("later")]
        self.assertEqual(alignment(old, new), [(0, 0), (2, 1)])
        self.assertEqual(alignment(old, [*new, old[2]]), [(0, 0)])


class Editorial(unittest.TestCase):
    """Write actual words, retaining every unlicensed position."""

    def test_splice(self) -> None:
        """The width of the answer moves all later text."""
        h = History()
        h.learn(
            pair(
                "Town outside Newtown has two gates",
                "Town outside New Town has two gates",
            )
        )
        given = tokens("Town outside Newtown has two houses")
        response = draft(h, given, Others(None))
        result = rewrite(given, response.offers, response.assignments["signed"])
        self.assertEqual(result, tokens("Town outside New Town has two houses"))
        with self.assertRaises(ValueError):
            rewrite(given[:2], response.offers, response.assignments["signed"])

    def test_persistence(self) -> None:
        """An earlier unchanged X is evidence even before the change was first seen."""
        other = pair("Old Mira stands", "Old Mira stands")
        for seq in ((SOURCE, other), (other, SOURCE)):
            h = History()
            for d in seq:
                h.learn(d)
                list(h.offers(SOURCE.old))
            response = draft(h, SOURCE.old, Others(None))
            self.assertEqual(response.offers[0].new_x, 1)
            self.assertEqual(response.assignments["all"], (("Mina",),))
            self.assertEqual(response.assignments["signed"], (("Mira",),))

    def test_repetition(self) -> None:
        """Two unopposed changes license a new place where the surroundings differ."""
        h = History()
        h.learn(SOURCE)
        row = tokens("Mira .")
        self.assertEqual(
            draft(h, row, Others(None)).assignments["extend"], (("Mira",),)
        )
        h.learn(pair("Trip to Mira costs more", "Trip to Mina costs more"))
        self.assertEqual(
            draft(h, row, Others(None)).assignments["extend"], (("Mina",),)
        )
        h.learn(pair("Born in Mira by sea", "Born in Mona by sea"))
        r = draft(h, row, Others(None))
        self.assertEqual(r.assignments["latest"], (("Mona",),))
        self.assertEqual(r.assignments["extend"], (("Mira",),))

    def test_feedback(self) -> None:
        """One generated word can supply the fourth observed position for another."""
        h = History()
        h.learn(
            pair(
                "x y north west Ciria old blue train Lena moved to port",
                "x y north west Siria old blue train Lina moved to port",
            )
        )
        row = tokens("x y south east Ciria old blue train Lena left in an ambulance")
        result = draft(h, row, Others(None))
        self.assertEqual(result.assignments["union"], (("Siria",), ("Lena",)))
        self.assertEqual(result.assignments["again"], (("Siria",), ("Lina",)))

    def test_background(self) -> None:
        """Use disjoint pages for independent controls. Count page ties in input order."""
        for page in range(100):
            self.assertNotEqual(partition(page, "reserve"), partition(page, "other"))
        with TemporaryDirectory() as parent:
            p = Path(parent) / "other.tsv"
            p.write_text("x\ty\t3\nx\tz\t3\n", encoding="ascii")
            self.assertEqual(Others(p).evidence(("x",), ("z",)), (3, 6, ("y",)))

    def test_future(self) -> None:
        """Nothing to the right of a reveal may affect any earlier written response."""
        earlier = Pair(123, 456, 0, 0, SOURCE)
        original = Pair(123, 456, 1, 1, SOURCE)
        after = Pair(123, 456, 1, 1, Passage(SOURCE.old, tokens("entirely unrelated")))
        a = learning([earlier, original], Others(None))
        b = learning([earlier, after], Others(None))
        self.assertEqual(a, b)
        self.assertEqual(decode(next(submit([a]))[1]), a)

    def test_crossed(self) -> None:
        """Reject a pair behind the last revealed position in the new order."""
        items = [Pair(123, 456, r, p, SOURCE) for r, p in enumerate((1, 3, 2, 5, 4))]
        with patch("ai.training.revisions.reuse.issue.rows", return_value=items):
            self.assertEqual(list(ordered("dev")), [[items[j] for j in (0, 1, 3)]])


class Counting(unittest.TestCase):
    """Examine the denominator and assessment without any lexical assumptions."""

    def test_quota(self) -> None:
        """An additional occurrence cannot collect the same credit twice."""
        samples: list[list[str]] = [list(x) for x in product("XY", repeat=3)]
        for old, new, reply in product(samples, repeat=3):
            m = Match(old, new, paired=False)
            edits = {i: y for i, y in enumerate(reply) if old[i] != y}
            n = (Counter(reply) & Counter(new)).total()
            self.assertEqual(m.copy + m.score(edits).net, n)
            h = Match(old, new, paired=True)
            self.assertEqual(
                h.copy + h.score(edits).net,
                sum(a == b for a, b in zip(reply, new, strict=True)),
            )

    def test_local(self) -> None:
        """Reject duplicate anchors. Use only the earlier versions in the packet."""
        lines = ["Town outside Mira has two lakes", "Rain in Mira is rare"]
        page = Article(Pair(123, 456, 0, 0, SOURCE), lines)
        record = blind(page, Others(None))
        expected = Outcome(
            123,
            456,
            0,
            "2025-01-01",
            "",
            ["Town outside Mina has two lakes", "Rain in Mira is rare"],
        )
        self.assertEqual(
            versions(record, paired=False)["signed"], {0: expected.body[0]}
        )
        original = record.proposals[0]
        item = trial(
            (0, original.offers[0], original.independent[0]), tokens(lines[0]), 2
        )
        self.assertEqual(item.outcome(whole(lines), whole(expected.body)), 1)
        self.assertEqual(item.outcome(whole(lines + lines), whole(expected.body)), -1)
        self.assertEqual(item.outcome(whole(lines), whole(lines)), 0)
        answers = First()
        self.assertIsNone(answers.consider(item, -1))
        self.assertIsNone(answers.consider(item, 1))
        self.assertIsNotNone(answers.consider(item, 0))
        self.assertIsNone(answers.consider(item, 0))
        shown = list(prepare(record, expected))
        self.assertEqual(shown[0].truth, "10")
        self.assertNotIn("Mina", shown[0].first)

    def test_third_choice(self) -> None:
        """Give each of three outcomes the same two flanks and a distinct spelling."""
        with TemporaryDirectory() as parent:
            p = Path(parent) / "other.tsv"
            p.write_text("Mira\tZara\t3\n", encoding="ascii")
            page = Article(
                Pair(123, 456, 0, 0, SOURCE), ["Town outside Mira has two lakes"]
            )
            record = blind(page, Others(p))
        audit = Local()
        for names in (["Mira"], ["Mina"], ["Zara"], ["Mira", "Zara"]):
            expected = Outcome(
                123,
                456,
                0,
                "2025-01-01",
                "",
                [f"Town outside {t} has two lakes" for t in names],
            )
            audit.page(record, expected, paired=False)
        self.assertEqual(audit.rivals["all"], Counter(("x", "y", "z", "unresolved")))
        self.assertEqual(audit.rivals["all"], audit.rivals["signed"])

    def test_records(self) -> None:
        """A valid compressed file with different bytes must fail verification."""
        with TemporaryDirectory() as parent:
            work = Path(parent)
            with redirect_stdout(StringIO()):
                write([(123, b"ok\n")], 1, work, "checked")
            self.assertEqual(list(verified(work, "checked", 0)), [b"ok\n"])
            with gzip.open(work / "checked.0.gz", "wb") as file:
                file.write(b"other\n")
            with self.assertRaises(ValueError):
                list(verified(work, "checked", 0))
