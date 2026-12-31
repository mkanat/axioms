"""Check the signed transfers, excluded alternatives and new reading displays."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard-library tests.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction
from itertools import permutations
from pathlib import Path

from ai.training.bridges.further.assess import Item, batches, marked
from ai.training.bridges.further.checks import Candidate, projection, select
from ai.training.bridges.further.discover import (
    Alignment,
    Group,
    View,
    allowed,
    digest,
    disjoint,
    double,
    local,
    opposite,
    proposals,
)
from ai.training.bridges.further.forecast import Agreement, count, place
from ai.training.bridges.further.report import Score, Trial, hits, relation
from ai.training.bridges.probe import Evidence
from ai.training.bridges.propose import Offer, Profile
from ai.training.bridges.sets import EDGES, ORDERS, Words
from ai.training.bridges.tables import Cells, Observation, numbers
from ai.training.completion.index import Index, build

ROOTS = [
    Words(("ears", "eyes", "feet", "hands"), 3, 0, 0, Fraction(1, 2)),
    Words(("hair", "patience", "teeth", "temper"), 4, 1, 1, Fraction(1, 3)),
]
W = ("cropped", "filling", "tireless", "industrious")
G = Group(W, Alignment(0, -1, 1, -1, "0213"))
METHODS: dict[str, tuple[int, ...]] = {
    "original": (0,),
    "crossed": (1, 2),
    "neighbors_b": (2,),
}
ROW = Observation(3, 2, 14)


class GroupTest(unittest.TestCase):
    """Check all assignments and ensure new exposure never makes its own link."""

    def test_assignment(self) -> None:
        """Every permutation preserves the intended exchange and its complement."""
        for permutation in permutations(range(4)):
            match = G._replace(row=G.row._replace(order="".join(map(str, permutation))))
            for k in range(3):
                roots = [ROOTS[0], ROOTS[1]._replace(winner=k)]
                u, v = match.row.votes(roots)
                self.assertEqual(u, 0)
                self.assertEqual(v, projection(match)[k])
                for a, b in ORDERS[v]:
                    self.assertIn(
                        tuple(sorted((permutation[a], permutation[b]))), ORDERS[k]
                    )
        self.assertEqual(G.row.panel(ROOTS), "agree")
        self.assertEqual(Alignment(0, -1, 1, -1).panel(ROOTS), "differ")

    def test_no_self_evidence(self) -> None:
        """A second sign of the same original is still the same source."""
        x = {(0, 1): 0, (0, -1): 0, (1, -1): 2}
        y = {(0, 1): 1, (0, -1): 1, (1, -1): 1}
        self.assertEqual(count(x, y, ROOTS), Agreement(2, 1, 2))
        self.assertEqual(count(x, x, ROOTS), Agreement(0, 0, 2))
        first = View(0, -1, [{w: ROW} for w in W])
        second = View(1, -1, [{W[i]: ROW} for i in (0, 2, 1, 3)])
        self.assertEqual(list(double([first, first])), [])
        self.assertEqual(proposals(list(double([first, second])), set()), [G])

    def test_exclude(self) -> None:
        """Any pre-existing direct relation among the six disqualifies the set."""
        cells = [{w} for w in W]
        for i, j in EDGES:
            self.assertEqual(
                list(allowed(cells, {(min(W[i], W[j]), max(W[i], W[j]))})), []
            )
        self.assertEqual(digest(W), digest((W[3], W[0], W[1], W[2])))
        self.assertEqual(len(disjoint([G, G])), 1)

    def test_offers(self) -> None:
        """Require two D books, one D donor, no earlier observation in A or B."""
        a = Profile([1] * 4, {1: [{}, {"silk": ROW}, {}, {}]})
        b = Profile([1] * 4, {1: [{}, {}, {}, {"vase": ROW}]})
        d = Profile(
            [1] * 4,
            {
                1: [
                    {
                        "silk": ROW,
                        "vase": ROW,
                        "past": ROW,
                        "both": ROW,
                        "same": Observation(4, 1, 2),
                        "thirst": ROW,
                    },
                    {},
                    {"both": ROW},
                    {},
                ]
            },
        )
        self.assertEqual(
            list(place(1, 1, {"past"}, (a, b), d)), [Offer(1, 1, 0, 1, "thirst", *ROW)]
        )

    def test_equal_quota(self) -> None:
        """Never compare balanced assignments with different donor counts."""
        rows = [Offer(0, 1, i, 1, f"letter{i}", *ROW) for i in range(4)]
        rows.append(Offer(0, 1, 0, 2, "more", *ROW))
        t = Trial(G, METHODS, rows)
        observed = {
            (W[1], "letter0", 1): Evidence(books=2),
            (W[0], "letter1", 1): Evidence(books=1),
            (W[2], "letter0", 1): Evidence(books=3),
            (W[1], "more", 1): Evidence(books=2),
        }
        self.assertEqual(hits(t, observed, 1).hits, [1, 1, 0])
        self.assertEqual(hits(t, observed, 1, "all").hits, [2, 1, 0])
        self.assertEqual(hits(t, observed, 1).value("crossed"), Fraction(1, 2))
        self.assertEqual(hits(t._replace(offers=rows[:3]), observed, 1).count, 0)
        self.assertEqual(hits(t, observed, -1).count, 0)

    def test_reselection(self) -> None:
        """Changing a single original assignment can remove the whole group."""
        c = Candidate(G, projection(G), Score(METHODS, 4, [2, 1, 0]))
        self.assertEqual(select([c, c], [0, 1]).groups, 1)
        self.assertEqual(select([c, c], [0, 1]).margin(), 37.5)
        self.assertEqual(select([c, c], [0, 2]).groups, 0)

    def test_reading(self) -> None:
        """Disallow the original words in contexts and guard against duplicate use."""
        x = "They gave their tireless support ."
        bad = "They gave their tireless hands ."
        words = list[str](f"{x} {bad}".split())
        selected = list(marked(words, {"tireless": {"tireless", "hands"}}))
        self.assertEqual(
            selected, [("tireless", 3, x.replace("tireless", "[tireless]"))]
        )
        rows = [Item(1, e, str(i), str(i + 1)) for i, e in enumerate(EDGES)]
        packets = batches(rows, "a")
        self.assertTrue(all(len(r) <= 1 for r in packets.values()))
        self.assertEqual(
            rows[0].show("a").split()[1:], rows[0].show("b").split()[2:0:-1]
        )
        trial = Trial(G, METHODS, [])
        labels = {(0, 1): ("SY", "CN"), (2, 3): ("UY", "UY")}
        self.assertEqual(relation(trial, labels, "SC").hits, [1, 0, 0])
        self.assertEqual(relation(trial, labels, "S").hits, [0, 0, 0])
        self.assertEqual(relation(trial, labels, "Y").hits, [1, 0, 0])


@unittest.skipUnless(shutil.which("g++"), "The book scanners need g++")
class WindowTest(unittest.TestCase):
    """Exercise both scanners with short independent position tables."""

    def test_books(self) -> None:
        """Include boundary positions and count punctuation against the width."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            raw = path / "rows"
            raw.write_text(
                "a x outside\nb x d\nb y d\na x c\na y c\na z c\na q c\na r c\na . c\nx d\nx d\nx d\na x outside\n",
                encoding="utf-8",
            )
            build(raw, path)
            t = Index(path)
            for name in ("profiles", "narrow"):
                subprocess.run(
                    [
                        "g++",
                        "-std=c++20",
                        Path(__file__).with_name(f"{name}.cpp"),
                        "-o",
                        path / name,
                    ],
                    check=True,
                )
            subprocess.run([path / "narrow", path / "text", path / "local"], check=True)
            self.assertEqual(local(path / "local", t, {"x", "y", "z"}), {("x", "y")})
            self.assertEqual(opposite(t, t.ids["d"], t.ids["x"], -1), {0, t.ids["b"]})
            numbers(path / "words.txt", [t.ids["x"]])
            numbers(path / "starts.txt", [t.starts[i] for i in (1, 10, 12)])
            subprocess.run(
                [
                    path / "profiles",
                    path / "text",
                    path / "words.txt",
                    path / "starts.txt",
                    path / "slice.cells",
                ],
                check=True,
            )
            c = Cells(path, "slice", t)
            self.assertEqual(c.totals["x"], 5)
            self.assertEqual(c.side("x", 1)["d"], Observation(4, 2, t.starts[1] + 1))
            self.assertNotIn("outside", c.side("x", 1))
            self.assertEqual(c.side("x", -1)[""].count, 3)
