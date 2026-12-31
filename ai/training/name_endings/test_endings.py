"""Exercise every change of origin on a small invented collection."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library test suite.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from typing import override

from ai.training.completion.index import Index, build
from ai.training.name_endings.after_name import BLANK, External, Votes, midway
from ai.training.name_endings.audit import raw
from ai.training.name_endings.changes import six
from ai.training.name_endings.equal import equal
from ai.training.name_endings.explain import continue_text
from ai.training.name_endings.forms import LOWER, OTHER, UPPER, encode, form
from ai.training.name_endings.gaps import gaps
from ai.training.name_endings.lengths import balanced
from ai.training.name_endings.letters import Graph, Walk, direct, rotate
from ai.training.name_endings.new_audit import check
from ai.training.name_endings.pairs import compare
from ai.training.name_endings.prompts import Item, initials, mentions
from ai.training.name_endings.puzzle import (
    availability,
    columns,
    greedy,
    intervals,
    suffixes,
    two_parts,
)
from ai.training.name_endings.renew import Trail, agree
from ai.training.name_endings.report import Case, measures, read_results
from ai.training.name_endings.run import (
    Table,
    Voting,
    batch,
    branch,
    draw,
    matches,
    observations,
)
from ai.training.name_endings.slots import METHODS, Proposals, aligned
from ai.training.name_endings.successor import construct, trails
from ai.training.name_endings.transfer import Reuse
from ai.training.name_endings.transfer import compare as proposals

ROWS = [
    "At the Amber Red factory .",
    "From the Amber Red offices .",
    "For the Amber Red group in Amber River .",
    "Near our Amber River .",
    "In our Amber River .",
    "River School opened .",
    "We saw River School .",
    "Red School held a meeting .",
    "Lake of Pines was quiet .",
    "Pines School is large .",
    "At Lake of Pines ( LP ) .",
    "We reached Lake",
    "Pines .",
    "They liked amber .",
    "Harbor Bay .",
    "Harbor Bay High .",
    "Harbor Bay Field .",
    "Harbor .",
    "Harbor .",
]


class TestEndings(unittest.TestCase):
    """Build an index without any titles or prompts."""

    @override
    def setUp(self) -> None:
        """Use the same integer positions and upper-case mask as the corpus."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        source = folder / "train.txt"
        source.write_text("\n".join(ROWS) + "\n", encoding="utf-8")
        build(source, folder / "index")
        self.index = Index(folder / "index")
        encode(source, self.index, folder / "forms")
        self.forms = (folder / "forms").read_bytes()
        self.of = tuple(self.index.encode(["of"]))
        self.graph = Graph(self.index, self.forms, frozenset({self.of}))

    def test_forms(self) -> None:
        """The same spelling in two positions can have different first letters."""
        self.assertEqual([form(x) for x in ("X", ".", "only")], [UPPER, OTHER, LOWER])
        self.assertEqual(len(self.forms), len(self.index.text))
        self.assertEqual(
            gaps(self.index, self.forms, {self.index.ids["was"]}), Counter({self.of: 1})
        )
        self.assertEqual(list(draw([6, 3, 7, 8, 2], 3)), [6, 7, 2])

    def test_witness(self) -> None:
        """Each training article contributes only once even with a repeated head."""
        rows = observations(
            self.index, self.forms, self.index.ids["amber"], self.graph.gaps
        )
        self.assertEqual([r.row for r in rows], [0, 1, 2, 3, 4])
        table = Table(rows)
        answer = table.propose(self.index, self.index.encode(["our"]))
        self.assertEqual(answer["modal"], (self.index.ids["red"],))
        self.assertEqual(answer["joint"], (self.index.ids["river"],))
        self.assertEqual(Table([]).propose(self.index, [])["column"], ())

    def test_blind_batch(self) -> None:
        """Write proposals without any title inventory, identifiers or target file."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "gaps.tsv").write_text("2\tof\n", encoding="utf-8")
            (root / "test.txt").write_text(
                "Near our Amber\nWe reached Lake\nNear our Unknown\n",
                encoding="utf-8",
            )
            batch(self.index, self.forms, root, "test", 512)
            (root / "test.keys").write_text(
                "1\t2\tmention\tAmber River\theld\n"
                "2\t2\tmention\tLake of Pines\theld\n"
                "3\t2\tmention\tUnknown\theld\n",
                encoding="utf-8",
            )
            answers = read_results(root, "test", 512)
            self.assertEqual(
                [r.choices["joint"] for r in answers],
                [("river",), ("of", "pines"), ()],
            )

    def test_bridge(self) -> None:
        """Cross the lower-case gap but never the end of a training row."""
        rows = observations(
            self.index, self.forms, self.index.ids["lake"], self.graph.gaps
        )
        exact = tuple(self.index.encode(["of", "Pines"]))
        self.assertEqual([r.cap for r in rows], [(), (), ()])
        self.assertEqual([r.gap for r in rows], [exact, exact, ()])
        self.assertEqual(Table(rows).permitted, [exact, exact, ()])
        self.assertEqual(Table(rows[1:]).permitted, [(), ()])
        self.assertEqual(
            direct(self.index, self.forms, self.index.ids["lake"], "lp"), exact
        )
        self.assertEqual(rotate("lps"), "lsp")

    def test_lookahead(self) -> None:
        """A more common first move can have weaker support on the next one."""
        a, r, s = self.index.encode(["Amber", "River", "School"])
        self.assertEqual(greedy(self.graph, a, "rs"), (self.index.ids["red"], s))
        self.assertEqual(self.graph.extend(a, "rs"), Walk(2, (r, s)))
        self.assertEqual(self.graph.extend(a, "rs", budget=1), Walk(0, ()))
        self.assertFalse(self.index.contains([a, r, s]))
        report = availability(self.index, "Amber", "ars", ["Amber", "River", "School"])
        self.assertTrue(report["all_parts"])

    def test_overlap(self) -> None:
        """Move from one repeated name to another without a literal witness."""
        a, span = (
            self.index.ids["lake"],
            tuple(self.index.encode(["of", "Pines", "School"])),
        )
        phrases = suffixes(self.graph, {a: [(0, "lps")]})
        self.assertEqual(two_parts(self.graph, phrases, a, "ps"), span)
        self.assertEqual(self.graph.extend(a, "ps"), Walk(1, span))
        self.assertFalse(self.index.contains([a, *span]))

    def test_columns(self) -> None:
        """A lowercase insertion should not use up an initial."""
        rows = observations(
            self.index, self.forms, self.index.ids["lake"], self.graph.gaps
        )
        positions = columns(self.forms, rows)
        span = tuple(self.index.encode(["of", "Pines"]))
        self.assertEqual(positions[0], Counter({span: 2}))
        self.assertEqual(intervals(self.index, positions, "p"), span)
        self.assertEqual(intervals(self.index, positions, "ps"), ())
        self.assertEqual(trails(self.index, Table(rows))[-1], (0,))

    def test_successor(self) -> None:
        """Three different longer names beat two stops only in a column vote."""
        rows = observations(
            self.index, self.forms, self.index.ids["harbor"], self.graph.gaps
        )
        table = Table(rows)
        offers = trails(self.index, table)
        results = construct(table, offers, [0] * len(rows))
        self.assertEqual(results["raw"], (*self.index.encode(["Bay", "."]), 0))
        self.assertEqual(results["spelling"], results["raw"])
        self.assertEqual(results["edge"], (self.index.ids["."], 0))
        self.assertEqual(results["separate"], results["edge"])
        self.assertFalse(any(construct(Table([]), [], []).values()))

    def test_external(self) -> None:
        """Never let an article used for the name vote again for the next Mass."""
        data = External(self.index, self.forms, self.graph.gaps, 512)
        amber, river, school = self.index.encode(["Amber", "River", "School"])
        data.exclude(amber)
        self.assertEqual(data.excluded, {0, 1, 2, 3, 4})
        self.assertEqual(data.rows((amber, river)), [])
        self.assertEqual(Votes([]).predict((), frozenset()), BLANK)
        observed = data.rows((river,))
        self.assertEqual([o.row for o in observed], [5, 6])
        self.assertEqual(Votes(observed).predict((), frozenset()), school)
        broad = data.rows((river,), infer_end=True)
        self.assertEqual([o.next_id for o in broad], self.index.encode(["opened", "."]))
        self.assertEqual(list(midway([1, 2, 3, 4, 5], 2)), [2, 4])
        self.assertEqual(equal((broad[:1], observed)), ())
        smaller, larger = equal((broad, observed + broad))
        self.assertEqual(smaller.records, broad)
        self.assertEqual(larger.records, [observed[0], broad[-1]])

    def test_resume(self) -> None:
        """Require a nonempty agreement and use End as a literal final position."""
        data = External(self.index, self.forms, self.graph.gaps, 512)
        lake, of, pines = self.index.encode(["Lake", "of", "Pines"])
        raw = (of, pines, self.index.ids["was"])
        self.assertTrue(agree((lake, of, pines), raw))
        self.assertFalse(agree((lake,), raw))
        self.assertFalse(agree((lake, pines), raw))
        guessed = Trail(self.index, data.rows((lake, of, pines)), 5).extend(())
        self.assertEqual(guessed, (*self.index.encode(["was", "quiet", "."]), 0))

    def test_prompt(self) -> None:
        """Continue the user-facing prefix exactly as in the batch vote."""
        name = tuple(self.index.encode(["Lake", "of", "Pines"]))
        table = Table(observations(self.index, self.forms, name[0], self.graph.gaps))
        results = continue_text(self.graph, table, [name[0]], name, 2048)
        self.assertEqual(results["other"], results["raw"])
        self.assertEqual(
            results["any"],
            (*self.index.encode(["of", "Pines", "was", "quiet", "."]), 0),
        )

    def test_six(self) -> None:
        """Separate missing local context from a missing continuation."""
        phrase = tuple(self.index.encode(ROWS[2].split()[:7]))
        totals: dict[str, Counter[str]] = defaultdict(Counter)
        guesses = {"raw": (), "other": phrase[1:]}
        six(self.index, (self.index.ids["bay"],), phrase, guesses, totals)
        six(self.index, (), tuple(reversed(phrase)), guesses, totals)
        self.assertEqual(totals["six"]["n"], 2)
        self.assertEqual(totals["six_seen_without_left"]["gain"], 1)
        self.assertEqual(totals["six_new"]["n"], 1)

    def test_slot(self) -> None:
        """Skip a variable alternative without reading into the next row."""
        data = External(self.index, self.forms, self.graph.gaps, 512)
        left = tuple(self.index.encode(["Red", "group", "in"]))
        rows = aligned(data, left)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].name, tuple(self.index.encode(["Amber", "River"])))
        lake = tuple(self.index.encode(["Lake", "of", "Pines"]))
        vote = Proposals(self.index, left, lake)
        vote.offer(rows[0])
        base: dict[str, tuple[int, ...]] = {"raw": (), "any": (), "last": ()}
        vote.revise(base)
        self.assertEqual(base["different"], (*lake[1:], self.index.ids["."], 0))
        self.assertEqual(base["fixed"], (*lake[1:], 0))
        self.assertEqual(base["shared"], ())

    def test_return(self) -> None:
        """Resume the whole spelling only after agreeing on its next Mass."""
        options = dict.fromkeys(METHODS, "3 4 5")
        options["pool"] = "3 4 6"
        name = (1, 3)
        matching = proposals(name, "\t".join(options.values()))
        self.assertEqual(matching["resume"], (3, 4, 5))
        self.assertEqual(matching["reverse"], (3, 4, 6))
        options["pool"] = "3 8 7"
        changed = proposals(name, "\t".join(options.values()))
        self.assertEqual(changed["resume"], (3, 8, 7))
        self.assertEqual(changed["reverse"], (3, 4, 5))

    def test_reuse(self) -> None:
        """An unseen head and tail can still contain a familiar continuation."""
        head = self.index.ids["lake"]
        tail = tuple(self.index.encode(ROWS[2].split()[:6]))
        audit = Reuse(self.index)
        audit.update((head,), tail, {"a": tail, "b": ()}, six=True, word=True)
        self.assertEqual(audit.totals["six_new"]["a"], 1)
        self.assertEqual(audit.totals["six_new"]["b"], 0)
        self.assertNotIn("six_suffix_new", audit.totals)
        self.assertFalse(audit.fresh((head, 0)))
        audit.update((head,), (1, -1), {"b": ()}, six=False, word=True)
        self.assertEqual(audit.totals["through_new_word"]["n"], 1)


class TestQuestions(unittest.TestCase):
    """Check prompt boundaries, individual choices and proper denominators."""

    def test_position(self) -> None:
        """Take the longer matching reference and reject later repeated heads."""
        words = [
            "One",
            "two",
            "three",
            "four",
            "five",
            "six",
            "Lake",
            "of",
            "Pines",
            "and",
            "Lake",
            ".",
        ]
        self.assertEqual(
            list(mentions(words, "Elsewhere", {"Lake"}, {"Lake of Pines"})),
            [Item(6, "Lake of Pines", "held")],
        )
        self.assertEqual(
            list(mentions(words, "Lake of Pines", {"Lake"}, {"Lake of Pines"})), []
        )
        self.assertEqual(
            list(mentions([*words[:7], "River"], "Elsewhere", {"Lake"}, set())), []
        )

    def test_letters(self) -> None:
        """Keep real initials only when there is no earlier literal code."""
        words = [
            "One",
            "two",
            "three",
            "four",
            "five",
            "six",
            "Lake",
            "of",
            "Pines",
            "(",
            "LP",
            ")",
            ".",
        ]
        self.assertEqual(list(initials(words)), [Item(6, "Lake of Pines", "LP")])
        self.assertEqual(list(initials(["LP", *words])), [])
        words[10] = "LX"
        self.assertEqual(list(initials(words)), [])

    def test_alternatives(self) -> None:
        """Distinguish a column vote from a decision about stopping."""
        items: list[tuple[tuple[int, ...], int]] = [
            ((), 3),
            ((), 3),
            ((6,), 3),
            ((7,), 3),
            ((8,), 3),
        ]
        self.assertEqual(branch(items, binary=False), ())
        self.assertEqual(branch(items, binary=True), (6,))
        self.assertEqual(matches((3, 4, 5), (3, 9, 5)), (1, 2))
        vote = Voting(Counter({(): 2, (3,): 1}), Counter())
        vote.add((3,), 5)
        vote.add((), 4)
        vote.add((), 1)
        self.assertEqual(vote.choice(()), ())
        self.assertEqual(vote.choice((), 1), (3,))

    def test_accuracy(self) -> None:
        """Single names cannot earn an initial continuation hit."""
        rows = [
            Case("1", "mention", ("west",), (), "", {"a": ()}),
            Case("2", "mention", ("east",), ("coast", "park"), "", {"a": ("coast",)}),
            Case("3", "mention", ("south",), ("bay",), "", {"a": ("bay", "park")}),
        ]
        totals = measures(rows, "a")
        self.assertEqual(totals["exact"], 1)
        self.assertEqual(totals["first"], 2)
        self.assertEqual(totals["short"], 1)
        self.assertEqual(totals["long"], 1)
        self.assertEqual(totals["whole"], 0)

    def test_pairs(self) -> None:
        """Two different references let us detect an exchange of contexts."""
        x = Case("1", "mention", ("a", "west"), (), "", {"a": (), "b": ("park",)})
        y = Case(
            "2", "mention", ("b", "west"), ("park",), "", {"a": ("park",), "b": ()}
        )
        true, crossed = (compare([(x, y)], method) for method in ("a", "b"))
        self.assertEqual((true["correct"], true["both"], true["crossed"]), (2, 1, 0))
        self.assertEqual(
            (crossed["correct"], crossed["flipped"], crossed["crossed"]), (0, 1, 2)
        )
        z = y._replace(choices={"a": ()})
        self.assertEqual(balanced([x, x, z], "a", include_tail=True), 0.5)
        self.assertAlmostEqual(balanced([x, x, z], "a", include_tail=False), 2 / 3)

    def test_audit(self) -> None:
        """Read full rows independently of the integer index."""
        items = ["red bay", "red park", "red hill", "red town"]
        required = {k: set(k.split()) for k in items}
        found, loose, co = raw(
            ["Red Bay", "Red , Park", "Hill of Red", "Town"], required, {"red": items}
        )
        self.assertEqual(found, set(items[:1]))
        self.assertEqual(loose, set(items[:2]))
        self.assertEqual(co, set(items[:3]))
        target = ["red , bay", "red hill", "red town"]
        checked = check(
            ["Red Bay", "Hill of Red", "Town"], set(target), {"red": target}
        )
        self.assertEqual(
            list(map(checked.__getitem__, target)), ["punctuation", "same", "separate"]
        )
        with self.assertRaisesRegex(ValueError, "Index missed"):
            check(["Red Hill"], set(target), {"red": target})
