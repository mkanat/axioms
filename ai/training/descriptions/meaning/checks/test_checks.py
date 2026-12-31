# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Run the complete lexical check on invented data without opening any corpora."""

from __future__ import annotations

import io
import sqlite3
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.corpus.entries.index import INDEX
from ai.training.descriptions.meaning.checks import (
    alternatives,
    audit,
    context,
    inventory,
    named,
    ratings,
    report,
    sample,
    uses,
    variants,
)
from ai.training.descriptions.meaning.checks import (
    comparisons as c,
)
from ai.training.descriptions.meaning.checks import (
    holdout as h,
)
from ai.training.descriptions.meaning.checks import (
    witness as w,
)
from ai.training.descriptions.meaning.checks.comparisons import Edge, Test

A = Edge("orchard", "grove", 1, 4, 3, 2, 30, 31)
B = Edge("orchard", "school", 0, 4, 2, 2, 30, 40)
C = Edge("smith", "forger", 2, 5, 2, 1, 80, 180)
D = Edge("mayor", "leader", 2, 7, 3, 2, 90, 170)
E = Edge("orchard", "silver", 0, 3, 2, 2, 30, 31)
P = A._replace(same_pages=4, same_origins=3, joint=5)
Q = B._replace(same_pages=2, same_origins=2, joint=16, former=1)


class Choices(unittest.TestCase):
    """Test strict screens, two-sided opportunities and unique packet assignment."""

    def test_strict(self) -> None:
        """Find a three-letter overlap even when a phrase boundary bisects it."""
        self.assertFalse(c.strict("fa st", "faster"))
        self.assertFalse(c.strict("times", "fame s"))
        self.assertFalse(c.strict("cat", "lion"))
        self.assertTrue(c.strict("bird", "gold"))

    def test_limits(self) -> None:
        """Check exact ratio boundaries and the stronger-rival priority."""
        stronger = B._replace(pages=8, target=124)
        self.assertEqual(c.rival(A, [E, stronger]), stronger)
        self.assertEqual(c.rival(A, [stronger, B, E]), B)
        self.assertIsNone(c.rival(A, [stronger._replace(pages=9)]))
        self.assertIsNone(c.rival(A, [stronger._replace(target=125)]))
        self.assertIsNone(c.rival(A, [B._replace(y="the river")]))
        self.assertIsNone(c.rival(A, [B._replace(y="torch")]))
        self.assertIsNone(c.rival(A, [B._replace(step=2)]))

    def test_shared_word(self) -> None:
        """Exclude rivals sharing an individual Mass in different positions."""
        p = A._replace(y="big grove")
        q = B._replace(y="school big")
        self.assertIsNone(c.rival(p, [q]))

    def test_reversals(self) -> None:
        """Require strict support-rate reversals in both directions with no ties."""
        self.assertEqual(c.edge("\t".join(Q.fields())), Q)
        self.assertEqual(c.edge("\t".join(P.fields())), P)
        self.assertEqual(c.disputed(P, [P, Q]), Q)
        self.assertIsNone(c.disputed(P, [Q, Q._replace(y="brass")]))
        self.assertIsNone(c.disputed(P, [Q._replace(target=170)]))
        self.assertIsNone(c.disputed(P, [Q._replace(same_pages=4, target=31)]))
        self.assertIsNone(c.disputed(P, [Q._replace(y="orchid")]))
        self.assertIsNone(c.rival(P, [Q], joint=True))
        self.assertEqual(c.rival(P, [Q], joint=False), Q)

    def test_exchange(self) -> None:
        """Hold the inventory fixed and exclude every chosen crossing."""
        (trial,) = c.crosses([A, C, D])
        self.assertEqual({trial.first, trial.second}, {C, D})
        self.assertEqual({x for x, _ in trial.pairs(proposed=False)}, {C.x, D.x})
        self.assertEqual({x for _, x in trial.pairs(proposed=False)}, {C.y, D.y})
        self.assertFalse(list(c.crosses([A, C, D, C._replace(y=D.y)])))
        self.assertFalse(list(c.crosses([C, D._replace(step=1)])))

    def test_reserve(self) -> None:
        """Every expression occurs only once in each complete pile."""
        pair = Test("rival", A, B)
        other = Test("rival", A, E)
        self.assertEqual(len(c.trim([pair, other])), 1)
        swap = Test("cross", C, D)
        tests = c.reading([pair], [swap])
        self.assertCountEqual(c.draw(tests, 2), tests)
        cards = list(sample.items(tests))
        self.assertEqual(len({q.tag for q in cards}), 6)
        self.assertEqual(len(list(sample.packets(cards))), 4)
        with self.assertRaises(ValueError):
            list(sample.packets(cards + cards))

    def test_draw(self) -> None:
        """Sample types before limiting any reader's vocabulary."""
        p = C._replace(step=3)
        z = A._replace(y="torch", step=3)
        choices = inventory.pools([A, B, p, D, z, A._replace(y="pie")])
        self.assertEqual(choices["first"], [A])
        self.assertEqual(choices["later"], [p, D])
        self.assertEqual(choices["third"], [p])
        self.assertEqual(choices["shared_later"], [z])
        chosen = inventory.unique(inventory.draw(choices))
        self.assertCountEqual(chosen.values(), [A, p, D, z])
        seen = []
        for _, batch in inventory.packs(list(chosen.values())):
            words = [w for tag in batch for w in chosen[tag].tokens]
            self.assertEqual(len(words), len(set(words)))
            seen.extend(batch)
        self.assertCountEqual(seen, list(chosen) * 2)


class Evidence(unittest.TestCase):
    """Use explicit dictionary rows and preserve ambiguity, scope and punctuation."""

    def test_gloss(self) -> None:
        """Join across whitespace, never across punctuation or separate glosses."""
        d = w.Index([("red fox", "canid"), ("fox", "canid"), ("wolves", "canid")])
        d.head(1, "Canid")
        d.gloss(1, 0, '["red","fox","red, fox","wolvesbane"]')
        self.assertFalse(d.references)
        d.gloss(1, 1, '["A Red fox (among others)."]')
        m = d.measure("red fox", "canid")
        self.assertEqual((m.from_y, m.from_x, m.mention, m.exact_case), (1, 0, 1, 0))
        self.assertFalse(d.measure("fox", "canid").witness)
        self.assertFalse(d.measure("wolves", "canid").witness)

    def test_kinds(self) -> None:
        """Keep entry-level and contradictory evidence without promoting either."""
        d = w.Index([A.key, B.key])
        d.head(1, A.x)
        d.head(2, A.y)
        d.relation(1, -1, "synonyms", A.y)
        d.relation(1, 0, "antonyms", A.y)
        d.relation(2, 0, "form_of", A.x)
        m = d.measure(*A.key)
        self.assertEqual((m.witness, m.opposite, m.form, m.entry_synonym), (0, 1, 1, 1))
        d.relation(2, 0, "synonyms", A.x)
        d.gloss(1, 1, '["grove"]')
        m = d.measure(*A.key)
        self.assertEqual((m.mutual, m.mention_both, m.synonym_exact), (1, 0, 1))
        self.assertFalse(d.measure(*B.key).headed)

    def test_source(self) -> None:
        """Confirm the exact local gloss or reported synonym in an original record."""
        raw: dict[str, object] = {
            "word": "Forest",
            "senses": [
                {
                    "synonyms": [
                        {"word": "Woods"},
                        {"word": "park", "source": "outside"},
                    ]
                },
                {"glosses": ["A stand of trees."]},
            ],
        }
        self.assertTrue(audit.original(raw, "forest", "woods", "synonym", 0))
        self.assertTrue(audit.original(raw, "forest", "a stand", "mention", 1))
        self.assertFalse(audit.original(raw, "forest", "wood", "synonym", 0))
        self.assertFalse(audit.original(raw, "forest", "park", "synonym", 0))
        self.assertFalse(audit.original(raw, "forest", "a stand", "mention", 0))
        self.assertFalse(audit.original(raw, "forest", "stand trees", "mention", 1))
        self.assertFalse(audit.original(raw, "forest", "tree", "mention", 1))

    def test_ratings(self) -> None:
        """Long or missing replies, wrong order and overconfident scoring all fail."""
        self.assertEqual(ratings.both("S", "N").same, 0)
        self.assertEqual(ratings.both("N", "L").close, 1)
        self.assertEqual(ratings.both("N", "O").close, 0)
        self.assertEqual(ratings.both("S", "U").unsure, 1)
        with self.assertRaises(ValueError):
            ratings.both("SN", "L")
        for response in ((), ["b L"], ["a SL"], ["a S", "b S"]):
            with self.assertRaises(ValueError):
                list(ratings.parse(response, ["a"]))

    def test_direction(self) -> None:
        """A dictionary mark can favor the unchosen alternative."""
        trial = Test("rival", A, B)
        d = w.Index([A.key, B.key])
        d.head(0, B.x)
        d.relation(0, 0, "synonyms", B.y)
        labels = {k: d.measure(*k) for k in (A.key, B.key)}
        later = {A.key: h.Confirmation(0, 2, 7, 3), B.key: h.Confirmation(1, 0, 7, 1)}
        counts = {i[:4]: i[4:] for i in h.evaluate([trial], labels, {}, later)}
        self.assertEqual(
            counts[("dictionary", "disjoint", "0", "aligned")],
            ("1", "1", "1", "0", "1", "0", "0"),
        )
        self.assertEqual(
            counts[("chosen", "cooccurring", "1", "aligned")],
            ("1", "1", "0", "1", "0", "1", "0"),
        )


class Passages(unittest.TestCase):
    """Test paragraph isolation, role judgments and available candidates."""

    def test_exposure(self) -> None:
        """Use whole phrases in a reserved article with one unambiguous span."""
        inputs = [
            b"very soon the next Orchard will be a Grove\n",
            b"In the next Orchard the School has another orchard\n",
            b"Orchard is short\n",
            b"\n",
            b"A Park is long enough when mentioned only once\n",
        ]
        checksum, result = context.select(
            [line for s in inputs for line in [inputs[0]] * 4 + [s]],
            {"orchard", "park is", "school", "the school"},
        )
        self.assertEqual(len(checksum), 64)
        self.assertEqual(len(result), 3)
        self.assertIn("orchard", result)
        self.assertEqual({x.row for x in result.values()}, {4, 9, 24})
        for x, p in result.items():
            self.assertIn("⟦ " + x + " ⟧", p.mark(x).casefold())
            self.assertFalse(p.contains("gro"))
            self.assertEqual(p.contains("grove"), p.row == 4)
        self.assertEqual(
            list(context.occurrences({"pie": {2}}, ("pie", "pie", "pie"))), []
        )

    def test_coverage(self) -> None:
        """Find all levels of the qualification and direct exposure decisions."""
        p = context.Passage(
            9, 1, ("An", "orchard", "at", "the", "School", "next", "to", "the", "grove")
        )
        q = context.Question(Test("disputed", P, Q), disputed=True, isolated=True)
        r = context.conditions(q, p, {Q.key})
        self.assertTrue(r.eligible)
        self.assertTrue(r.reciprocal)
        self.assertEqual(r.shown, 3)
        self.assertNotIn("disputed_hidden", list(uses.panels(r)))
        few = Q._replace(same_pages=1)
        omitted = q._replace(test=Test("disputed", P, few))
        absent = context.conditions(omitted, None, set())
        self.assertFalse(absent.eligible)
        self.assertFalse(absent.reciprocal)
        self.assertEqual(absent.row, -1)
        with self.assertRaises(ValueError):
            p.mark("school")

    def test_assent(self) -> None:
        """Readers can agree about application but disagree about meaning."""
        v = uses.both("NA", "DA")
        self.assertEqual((v.close, v.applies, v.close_applies), (0, 1, 0))
        z = uses.both("SA", "SU")
        self.assertEqual((z.close, z.applies, z.same, z.unsure_support), (1, 0, 1, 1))
        with self.assertRaises(ValueError):
            uses.both("SD", "SN")

    def test_specific(self) -> None:
        """Count the full expression at this article, regardless of which side won."""
        self.assertEqual(named.matches("red fox", "a Red fox"), (1, 0))
        self.assertEqual(named.matches("red fox", "RED FOX"), (1, 1))
        self.assertEqual(named.matches("red fox", "red , fox"), (0, 0))
        self.assertEqual(named.matches("box", "boxer"), (0, 0))
        a = uses.both("NR", "NR")
        b = uses.both("DA", "DA")
        self.assertEqual(
            dict(named.comparisons(a, b)),
            {"close": True, "applies": False, "elected": True},
        )


def tiny(folder: Path) -> None:
    """Build a miniature evaluation database with two marked-source traps."""
    with closing(sqlite3.connect(folder / INDEX)) as db, db:
        db.executescript("""
          CREATE TABLE entries(id INTEGER, head TEXT, source TEXT);
          CREATE TABLE relations(entry INTEGER, sense INTEGER, kind TEXT, target TEXT, source TEXT);
          CREATE TABLE senses(entry INTEGER, sense INTEGER, glosses TEXT);
          INSERT INTO entries VALUES (11,'orchard',''), (22,'forger',''), (33,'leader','external');
          INSERT INTO relations VALUES (11,0,'synonyms','grove',''),(11,0,'synonyms','school','elsewhere');
          INSERT INTO senses VALUES (22,0,'["smith"]'),(33,0,'["mayor"]');
        """)


class Replay(unittest.TestCase):
    """Replay frozen files and verify all important denominators."""

    def test_paired(self) -> None:
        """Test differing reciprocal votes, duplicated readings and fixed outcomes."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            base = Path(temp)
            source = base / "edges.tsv"
            sample.table(source, " ".join(c.FIELDS), (a.fields() for a in [P, Q]))
            (base / "words").write_text("\norchard\ngrove\nschool\n", encoding="utf-8")
            for name in variants.NAMES:
                y = 3 if name.endswith(".anywhere") else 2
                (base / name).write_bytes(
                    variants.ELECTED.pack(1, 0, 0, y, 0, 0, 4, 3, 2, 1)
                )
            root = base / "trial"
            sample.generate(source, root, base)
            inventory.generate(root)
            tiny(base)
            w.external(root, base)
            alternatives.score(root)
            records = (root / "disagreements.tsv").read_text(encoding="utf-8")
            self.assertIn(
                "p3.fraction\tp3.anywhere\tX\tstrict\t1\t1\t1\t0\t1\t0\t0", records
            )
            self.assertIn(
                "p3.fraction\tp3.anywhere\tY\tstrict\t0\t0\t0\t0\t0\t0\t0", records
            )
            paragraph = base / "invented.txt"
            paragraph.write_text(
                "\n\n\n\nYou can see an Orchard from this hill .\n", encoding="utf-8"
            )
            context.generate(root, paragraph)
            (case,) = context.panel(root)
            self.assertTrue(case.disputed)
            self.assertTrue(case.isolated)
            forms = root / "context"
            draw = root / "inventory"
            for folder, allowed, response in (
                (root, ratings.ALPHABET, "S"),
                (draw, ratings.ALPHABET, "L"),
                (forms, uses.ALLOWED, "LR"),
            ):
                (folder / "answers").mkdir()
                for name, tags in ratings.displays(folder).items():
                    lines = "".join(f"{tag} {response}\n" for tag in tags)
                    (folder / "answers" / (name + ".txt")).write_text(
                        lines, encoding="utf-8"
                    )
                ratings.merge(folder, folder / "ratings.tsv", allowed)
            inventory.score(root, draw / "ratings.tsv")
            self.assertIn(
                "first\tall\t1\t1\t1\t1\t1\t0\t0",
                (draw / "scores.tsv").read_text(encoding="utf-8"),
            )
            uses.score(root, forms / "ratings.tsv", root / "ratings.tsv")
            report.report(root, root / "ratings.tsv")
            audit.recount(root, root / "ratings.tsv", forms / "ratings.tsv")
            (base / "train.clean.txt").write_bytes(b"\n\n\n\nGrove\n")
            (base / "train.clean.idx").write_bytes(pack("<6Q", 0, 1, 2, 3, 4, 10))
            replies = forms / "ratings.tsv"
            with self.assertRaises(ValueError):
                named.score(root, replies, "0" * 64, base)
            named.score(root, replies, sample.digest(replies), base)
            self.assertIn(
                "disputed_hidden\telected\tentire\t1\t1\t1\t0\t1\t0\t0",
                (forms / "named.tsv").read_text(encoding="utf-8"),
            )
            scores = (forms / "scores.tsv").read_text(encoding="utf-8")
            for panel in (
                "disputed",
                "disputed_hidden",
                "disputed_minimum",
                "disputed_reciprocal",
                "repeated",
                "repeated_hidden",
            ):
                self.assertIn(f"{panel}\t0\tclose\t1\t1\t1\t1\t0\t0\t1", scores)
                self.assertIn(f"{panel}\t0\tclose_applies\t1\t1\t0\t0\t0\t0\t1", scores)
            self.assertIn(
                "P\t1\t1\t1\t0\t0\t1", (forms / "shift.tsv").read_text(encoding="utf-8")
            )
            packet = next((forms / "packets").glob("*.txt"))
            packet.write_text("changed", encoding="utf-8")
            with self.assertRaises(ValueError):
                sample.verify(forms)

    def test_all(self) -> None:
        """Run sealed comparison, lexical lookup, reader merge, and reserve tests."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            base = Path(temp)
            source = base / "edges.tsv"
            sample.table(
                source, " ".join(c.FIELDS), (a.fields() for a in [A, B, E, C, D])
            )
            root = base / "trial"
            sample.generate(source, root)
            tiny(base)
            w.external(root, base)
            labels = w.read_marks(root)
            self.assertEqual(
                {k for k, m in labels.items() if m.witness}, {A.key, C.key}
            )
            self.assertEqual(len(labels), 6)
            (root / "answers").mkdir()
            for name, tags in ratings.displays(root).items():
                lines = "".join(f"{tag} U\n" for tag in tags)
                (root / "answers" / (name + ".txt")).write_text(lines, encoding="utf-8")
            ratings.merge(root, root / "ratings.tsv")
            report.report(root, root / "ratings.tsv")
            self.assertIn(
                "cross\tdisjoint\t0\twitness\t1\t2\t1\t0\t1\t0\t0\n",
                (root / "matching.tsv").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "rival\treading\t0\tunsure\t1\t1\t1\t1\t0\t0\t1\n",
                (root / "readings.tsv").read_text(encoding="utf-8"),
            )
            later = base / "reserve.tsv"
            sample.table(
                later,
                "source target aligned unaligned offered_x offered_y",
                [(*A.key, "1", "0", "3", "1"), (*B.key, "0", "1", "3", "4")],
            )
            h.score(later, root, root / "ratings.tsv")
            self.assertIn(
                "dictionary\tdisjoint\t0\taligned\t1\t1\t1\t0\t1\t0\t0",
                (root / "holdout.tsv").read_text(encoding="utf-8"),
            )
            source.write_text("changed\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                sample.verify(root)
