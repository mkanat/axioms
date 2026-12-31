"""Check positional evidence, transfer and controls on small, invented rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import io
import unittest
from collections import Counter
from contextlib import redirect_stdout
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index, build
from ai.training.corpus.prepare import number
from ai.training.utterances.changes import Vote, cells, decide
from ai.training.utterances.cross import Corpus, opportunities, reply
from ai.training.utterances.growth import pending
from ai.training.utterances.indirect import Bridges, paths
from ai.training.utterances.larger import order, partition
from ai.training.utterances.matched import Sample
from ai.training.utterances.matrix import END, START, Matrix, Proposal, bit
from ai.training.utterances.measure import score
from ai.training.utterances.observe import MAX_ROWS, observe, simple, witnesses
from ai.training.utterances.origins import Columns
from ai.training.utterances.prose import segments
from ai.training.utterances.run import Changes, Openings, Source, spell, trace
from ai.training.utterances.study import Trial
from ai.training.utterances.visible import Pair, choose
from ai.training.utterances.walking import Step
from ai.training.utterances.writer import columns, endings, resolve, select


class AlignmentTests(unittest.TestCase):
    """Exercise the observations and first-choice rules, not English grammar labels."""

    def test_end_to_end(self) -> None:
        """Change the subject and a later possessive at a new distance from it."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            path = Path(temp)
            text = path / "train"
            text.write_text(
                "Tom sees his bag .\n"
                "Mary sees her bag .\n"
                "tom sees HIS bag .\n"
                "Tom found his book .\n"
                "Mary found her book .\n"
                "Tom forgot all his money !\n"
                "Mary forgot all three .\n",
                encoding="utf-8",
            )
            build(text, path / "index")
            index = Index(path / "index")
            self.assertEqual(len(simple(index, 4)), 5)
            observe(index, path / "pairs")
            after = dict(decide(cells(index, path / "pairs", "after")))
            self.assertEqual(dict(partition(index, path / "pairs")), after)
            distance = dict(decide(cells(index, path / "pairs", "distance")))
            rules = Changes(after, {}, distance)
            prefix = tuple(index.encode(["Mary", "forgot", "all"]))
            opening = Openings(index, [prefix], 3)
            result = rules.select(opening.rows(prefix))
            if not result:
                self.fail("Missing an observed row")
            self.assertEqual(result.sources, 1)
            self.assertEqual(result.chosen.row, 5)
            endings = rules.continuations(result.chosen, 3)
            self.assertEqual(spell(index, endings["copy"]), "his money !")
            self.assertEqual(spell(index, endings["oneway"]), "her money !")
            self.assertEqual(endings["distance"], endings["copy"])
            self.assertFalse(index.contains(endings["oneway"][:-1]))

    def test_overfull(self) -> None:
        """Reject the whole group if more than eight versions are observed."""
        group: list[tuple[int, tuple[int, ...]]] = [
            (i, (i, 100, 101, i + 1)) for i in range(MAX_ROWS + 1)
        ]
        self.assertEqual(len(list(witnesses(group[:-1], 0, 3))), 28)
        self.assertEqual(list(witnesses(group, 0, 3)), [])

    def test_direction(self) -> None:
        """A strict forward majority can fail when read backward."""
        pairs = [(1, 2, 3, 4, 0)] * 2 + [(1, 2, 5, 4, 0)] * 2
        table = dict(decide(pairs))
        self.assertEqual(table[(1, 2, 3, 0)], Vote(4, 2, 2, 4))
        self.assertFalse(table[(1, 2, 3, 0)].symmetric())
        self.assertNotIn((2, 1, 4, 0), table)

    def test_unchanged(self) -> None:
        """Count unresolved and unmoved alternatives against each proposed change."""
        pairs = [(1, 2, 3, 4, 0)] * 2
        self.assertEqual(dict(decide(pairs[:1])), {})
        self.assertIn((1, 2, 3, 0), dict(decide([*pairs, (1, 2, 3, 3, 0)])))
        self.assertNotIn(
            (1, 2, 3, 0), dict(decide([*pairs, (1, 2, 3, 3, 0), (1, 2, 3, 5, 0)]))
        )

    def test_next_origin(self) -> None:
        """Preserve a two-step change under every renaming of its six Masses."""
        for a, b, u, v, w, z in permutations(range(1, 7)):
            changes = Changes(
                {(a, b, u, 0): Vote(v, 2, 2, 2), (u, v, w, 0): Vote(z, 2, 2, 2)}, {}, {}
            )
            source = Source(3, 0, a, b, (u, w, 7))
            tails = changes.continuations(source, 4)
            self.assertEqual(tails["oneway"], (v, w, 7))
            self.assertEqual(tails["walk"], (v, z, 7))

    def test_restore(self) -> None:
        """Explain why a word stays put when the opening would have moved it."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            path = Path(temp)
            text = path / "train"
            text.write_text("a b u v w z .\n", encoding="utf-8")
            build(text, path / "index")
            index = Index(path / "index")
            a, b, u, v, w, z = index.encode(["a", "b", "u", "v", "w", "z"])
            rules = Changes(
                {
                    (a, b, u, 0): Vote(v, 4, 4, 4),
                    (a, b, w, 0): Vote(z, 2, 3, 3),
                    (u, v, w, 0): Vote(w, 6, 8, 8),
                },
                {},
                {},
            )
            source = Source(0, 0, a, b, (u, w, w))
            result = rules.continuations(source, 4)
            self.assertEqual(result["oneway"], (v, z, z))
            self.assertEqual(result["walk"], (v, w, w))
            with redirect_stdout(io.StringIO()) as output:
                trace(index, rules, source, result["walk"], walk=True)
            self.assertEqual(output.getvalue().count("w → w (6/8 forward"), 2)

    def test_tie(self) -> None:
        """Take the first source ID when different changes have equal support."""
        old = Source(10, 0, 1, 2, (3, 7))
        early = Source(2, 1, 5, 6, (4, 7))
        changes = Changes(
            {(1, 2, 3, 0): Vote(4, 3, 3, 3), (5, 6, 4, 0): Vote(4, 3, 3, 3)}, {}, {}
        )
        choice = changes.select([old, early])
        if choice is None:
            self.fail("Missing source")
        self.assertEqual(choice.tied, 2)
        self.assertEqual(choice.chosen, early)
        self.assertEqual(choice.active, old)

    def test_indirect(self) -> None:
        """Require two distinct middle Masses and the return path, ignoring direct votes."""
        edges = {
            (1, 3): {2: 9, 5: 6, 7: 8},
            (5, 6): {1: 3, 2: 4},
            (7, 8): {1: 3, 2: 4},
            (2, 4): {5: 6, 7: 8},
        }
        self.assertEqual(list(paths(edges, 1, 2, 3)), [(6, 4), (8, 4)])
        proposal = Bridges(edges).infer(1, 2, 3)
        self.assertEqual(proposal, (4, 3, 4))
        edges[(2, 4)].pop(7)
        self.assertEqual(Bridges(edges).infer(1, 2, 3), (3, 3, 3))

    def test_exact(self) -> None:
        """Separate the last word from the mark and count unanswered questions."""
        trial = Trial(1, 1, "", "mary forgot", "her bag .")
        stats: Counter[str] = Counter()
        score(trial, {"copy": "his bag .", "oneway": "her bag !"}, "oneway", stats)
        score(trial, {"copy": "", "oneway": ""}, "oneway", stats)
        self.assertEqual(stats["n"], 2)
        self.assertEqual(stats["answered"], 1)
        self.assertEqual(stats["first2"], 1)
        self.assertEqual(stats["lex"], 1)
        self.assertEqual(stats["exact"], 0)

    def test_visible_changes(self) -> None:
        """Recognize the two aligned positions even when a raw opening ceases to fit."""
        shifts = Changes(
            {
                (1, 2, 3, 0): Vote(4, 3, 4, 6),
                (1, 2, 5, 0): Vote(6, 7, 8, 9),
                (3, 4, 5, 0): Vote(7, 8, 8, 8),
            },
            {},
            {},
        )
        query = (2, 8, 8, 4)
        selected = choose(shifts, {(1, 8, 8, 3): 7, (2, 8, 8, 3): 1}, [query], 4)
        self.assertIn("paired", selected[query])
        self.assertEqual(selected[query]["paired"][2:], (-7, 0, 3))
        self.assertNotIn("reciprocal", selected[query])
        tails = Pair(1, 2, 3, 4).project(shifts, (5, 9))
        self.assertEqual(tails["initial"], (6, 9))
        self.assertEqual(tails["walk"], (7, 9))

    def test_keeping_an_ending(self) -> None:
        """Recover an ending only on the evidence allowed by the control."""
        previous = {"oneway": "her boots .", "copy": "his boots ."}
        self.assertEqual(pending(previous, "got her", "socks .", "oneway"), "boots .")
        self.assertEqual(pending(previous, "got her", "socks .", "copy"), "socks .")
        self.assertEqual(pending(previous, "got the", "socks .", "oneway"), "socks .")
        self.assertEqual(pending(previous, "got the", "socks .", ""), "boots .")

    def test_segments(self) -> None:
        """Reject fragments, interior punctuation and intervals that are too short."""
        text = "She knows the score . It , too , was true ! She did ? He saw the car ! He went home"
        self.assertEqual(
            list(segments(text, 3)),
            [
                (0, ["she", "knows", "the", "score", "."]),
                (15, ["he", "saw", "the", "car", "!"]),
            ],
        )

    def test_sample(self) -> None:
        """Keep the same smallest distinct ranks regardless of order or repetition."""
        rows = ["alpha", "beta", "gamma", "beta", "beta", "delta"]
        selected = set(sorted(set(rows), key=lambda t: number("sample " + t))[:2])
        for sequence in (rows, rows[::-1], sorted(rows)):
            sample = Sample(2)
            for item in sequence:
                sample.add(item)
            self.assertEqual(sample.rows, selected)
            self.assertEqual(len(sample.heap), 2)
        empty = Sample(0)
        empty.add("delta")
        self.assertFalse(empty.rows)
        self.assertEqual(order("a b c d .\n")[0], number("order a b c d ."))

    def test_crossed(self) -> None:
        """Translate the exchange by literal word even when the two vocabularies differ."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            path = Path(temp)
            text = path / "train"
            text.write_text(
                "Tom kept all his gloves .\nMary did too .\n", encoding="utf-8"
            )
            build(text, path / "a")
            text.write_text(
                "Mary likes her car .\nTom sold his car .\n", encoding="utf-8"
            )
            build(text, path / "b")
            a, b = Index(path / "a"), Index(path / "b")
            old, new, u, v = b.encode(["tom", "mary", "his", "her"])
            own = Corpus(a, Changes({}, {}, {}))
            other = Corpus(b, Changes({(old, new, u, 0): Vote(v, 3, 4, 4)}, {}, {}))
            source = Source(
                0,
                0,
                a.ids["tom"],
                a.ids["mary"],
                tuple(a.encode(["his", "gloves", "."])),
            )
            self.assertEqual(
                reply(own, other, source),
                (0, "his gloves .", "his gloves .", "her gloves ."),
            )
            stats = opportunities(own, other, iter([source]), "her gloves .")
            self.assertEqual(stats["some local"], 0)
            self.assertEqual(stats["one away foreign"], 1)
            self.assertEqual(stats["local act at gap"], 0)
            self.assertEqual(stats["foreign correct at gap"], 1)
            self.assertEqual(stats["both act at gap"], 0)
            wrong = opportunities(own, other, iter([source]), "her gloves !")
            self.assertEqual(wrong["same length & mark"], 0)

    def test_signs(self) -> None:
        """Distinguish a missing signed position from missing cooccurrence."""
        first = (START, 1, 2, 3, 4, 5, 6, 7, END)
        changed = (START, 1, 2, 3, 4, 8, 9, 7, END)
        query = Proposal(first, changed, 4, (5, 6))
        matrix = Matrix([query])
        matrix.observe(first)
        matrix.observe((START, 1, 2, 3, 8, 4, 9, 7, END))
        self.assertEqual(matrix.rows[8][4], bit(-1))
        self.assertEqual(matrix.rows[8][9], bit(-2))
        self.assertEqual(matrix.rows[9][8], bit(2))
        result = matrix.allow(query)
        self.assertTrue(result["together"])
        self.assertFalse(result["all"])
        self.assertFalse(result["origin"])
        matrix.observe(changed)
        self.assertTrue(matrix.allow(query)["all"])

    def test_weakest_position(self) -> None:
        """Keep signed counts, opposite offsets and cooccurrences distinct."""
        columns = Columns([1])
        columns.observe((1, 2, 3, 4, 5))
        columns.observe((2, 1, 4, 3, 5))
        columns.observe((1, 2, 4, 5))
        scores = columns.scores(1, 1, (2, 4, 5))
        self.assertEqual(scores["first"], 2)
        self.assertEqual(scores["mark"], 2)
        self.assertEqual(scores["position"], 1)
        self.assertEqual(scores["together"], 3)
        self.assertEqual(scores["reverse"], 0)
        self.assertEqual(columns.groups[1][2][-1], 1)

    def test_second_step(self) -> None:
        """Keep new changes distinct from restorations of a copied word."""
        carried = {"copy": "a b c .", "oneway": "x y c ."}
        q = Trial(1, 1, "", "example", "")
        for final, kind in (
            ("x y z .", "add"),
            ("x b c .", "undo"),
            ("x z c .", "replace"),
            ("x b z .", "mixed"),
        ):
            self.assertEqual(Step(q, {**carried, "walk": final}).kind(), kind)

    def test_interactive_choice(self) -> None:
        """Select the later source by independent occurrences of the required offsets."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            folder = Path(temp)
            text = folder / "train"
            text.write_text(
                "Old sees the blue key .\nOld sees the blue pen .\nNew keeps a red pen .\nNew loves a red pen .\nnew LOVES a red pen .\n",
                encoding="utf-8",
            )
            build(text, folder / "index")
            book = Index(folder / "index")
            prefix = tuple(book.encode(["new", "sees", "the", "blue"]))
            evidence = columns(book, {prefix[0], prefix[2]})
            self.assertEqual(evidence.groups[prefix[0]][book.ids["pen"]][4], 2)
            matrix = Columns([prefix[0], prefix[2]])
            matrix.fill(book)
            self.assertEqual(evidence.groups, matrix.groups)
            changes = Changes({}, {}, {})
            choice = select(book, changes, prefix)
            if choice is None:
                self.fail("Missing matching row")
            self.assertEqual(choice.row, 1)
            answer = endings(book, changes, choice, prefix)
            resolve([answer])
            self.assertEqual(answer["fallback"], "pen .")
