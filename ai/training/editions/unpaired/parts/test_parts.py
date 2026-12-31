# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise nested overlap masks, blinded training evidence and paired scoring."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import Ref
from ai.training.editions.unpaired.parts.design import CASES, Case, Side, masks
from ai.training.editions.unpaired.parts.evidence import (
    audit,
    check,
    interventions,
    remote,
    unique,
)
from ai.training.editions.unpaired.parts.measure import Counts, table
from ai.training.editions.unpaired.parts.run import Job
from ai.training.editions.unpaired.parts.trace import Attempt, controls, witnesses
from ai.training.editions.unpaired.parts.verify import subset, successes
from ai.training.editions.unpaired.probe import Reply, Vote
from ai.training.editions.unpaired.write.reference import SIX, Key, Wanted
from ai.training.editions.unpaired.write.run import HEADER, WRITERS

if TYPE_CHECKING:
    from ai.training.editions.unpaired.cohort import Pair, Words


class Inventories(unittest.TestCase):
    """Check the exact effect of excluding one wording at a time."""

    def test_masks(self) -> None:
        """Both selection implementations must agree for incomplete groups too."""
        refs = [Ref(b, 1, i + 1) for b in ("GEN", "EXO", "NUM") for i in range(17)]
        keys = [f"{r.book} {r.chapter} {r.verse}" for r in refs]
        draw = masks(refs)
        self.assertEqual(len(draw["rows"]), 48)
        self.assertEqual(draw, masks(refs[::-1]))
        for case in CASES:
            allowed = draw[case.unit]
            x, y = subset(keys, case)
            for i, ref in enumerate(refs):
                want = case.select(allowed[ref]) if ref in allowed else (False, False)
                self.assertEqual((i in x, i in y), want)
            if case.unit == "rows":
                self.assertEqual(
                    (len(x), len(y), len(x & y)), (24, 24, 6 * case.quarters)
                )
                if case.quarters:
                    prior, other = subset(
                        keys, Case("rows", case.quarters - 1, case.side)
                    )
                    self.assertEqual(prior, x)
                    self.assertLess(prior & other, x & y)
            elif not case.quarters:
                self.assertFalse({refs[i].book for i in x} & {refs[i].book for i in y})
        with self.assertRaisesRegex(ValueError, "distinct"):
            masks([*refs, *refs])

    def test_ambiguity(self) -> None:
        """Punctuation must not conceal two identical alphabets from the audit."""
        texts: list[Words] = [("an", "oak"), ("an", "oak", "!"), ("a", "maple")]
        side = Side(texts, [Ref("GEN", 1, i + 1) for i in range(3)])
        self.assertEqual(unique(side), {2})
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            check([(0, 1)], unique(side), {1})
        with self.assertRaisesRegex(ValueError, "Repeated"):
            check([(0, 1), (1, 1)], {0, 1}, {0, 1})

    def test_mistakes(self) -> None:
        """A lost true match need not have its replacement in the shared part."""
        refs = [Ref("GEN", 1, i + 1) for i in range(9)]
        a = Side([(w,) for w in "abcdef"], refs[:6])
        b = Side([(w,) for w in "ABCDEF"], refs[:3] + refs[6:])
        chosen = [(0, 0), (1, 2), (2, 3), (3, 4)]
        r = audit(a, b, {(("b",), ("C",))}, chosen, [(1, 1)])
        for name in ("correct", "gained", "lost", "neither", "one", "both", "attested"):
            self.assertEqual(r[name], 1)
        self.assertEqual(r["shared"], 3)
        self.assertEqual(r["adjacent"], 1)
        options = interventions(a, b, {"first": chosen, "second": chosen}, 2, {})
        self.assertEqual(options["verified"], [(0, 0)])
        self.assertEqual(options["oracle"], [(0, 0), (1, 1), (2, 2)])
        self.assertEqual(set(options["shuffle_errors"]) & set(chosen), {(0, 0)})
        self.assertEqual(len(options["thin"]), 2)
        self.assertEqual(options["thin"], options["thin_first"])
        for name in ("shuffle_errors", "shuffle"):
            for n in (0, 1):
                self.assertCountEqual(
                    [p[n] for p in options[name]], [p[n] for p in chosen]
                )

    def test_hidden_phrase(self) -> None:
        """A run in either omitted wording blocks the diagnostic subset."""
        x, y = Ref("GEN", 1, 1), Ref("EXO", 1, 1)
        line = ("as", "it", "came", "to", "pass")
        other = ("a", "report", "of", "him")
        complete: dict[Ref, Pair] = {
            x: (line, other),
            y: (("what", "this", "might", "be"), ("come", "near", "the", "fire")),
        }
        self.assertTrue(remote(x, y, complete))
        complete[y] = (("of", "a", "report", ",", "of", "him"), complete[y][1])
        self.assertFalse(remote(x, y, complete))
        complete[y] = (("simple",), complete[y][1])
        self.assertFalse(remote(x, y, complete))


class Evaluation(unittest.TestCase):
    """Check the two scoring paths independently of large text collections."""

    def test_witnesses(self) -> None:
        """Do not count two sites from one row or a vote for a later position."""
        q = Attempt(0, "buy a ticket\ttake", ("one",), "two", "one")
        v = Vote(0, 0, 1, ("buy", "a"), ("take", "one"), 3, 2, ((1, 0, 0), (3, 0, 0)))
        self.assertEqual(witnesses(q, Reply(q.words, [v])), v)
        self.assertIsNone(witnesses(q, Reply(q.words, [v._replace(y=1)])))
        repeated = v._replace(sites=((1, 0, 0), (1, 4, 1)))
        self.assertIsNone(witnesses(q, Reply(q.words, [repeated])))
        rows = ["a\tb", "buy a\ttake one", "a b\tc d", "buy a\ttake one", "a b\tc"]
        self.assertEqual(controls(rows, v), [2, 4])

    def test_books(self) -> None:
        """Preserve positive, negative and cancelling margins across two halves."""
        first, second = Counts(), Counts()
        books = {"a": 3, "b": 12, "c": 16}
        first.update(31, 19, 5, books)
        second.update(31, 1, 17, books)
        first.include(second)
        self.assertEqual(first.fields(), (10, 4, 4, 2, 2, 1, 1, 1))

    def test_early_end(self) -> None:
        """A correct prefix followed by End cannot count as six real tokens."""
        goal = "a b c d e f"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            job = Job("a-b", root, root, ("second",))
            key = Key(
                [Wanted(6, "a", goal, goal + " [End]"), Wanted(1, "a", goal, "")],
                {"A": 3},
                {"six": 3},
            )
            with job.ledger("second").open("w", encoding="utf-8") as out:
                out.write(HEADER)
                for k, text in ((6, goal + " [End]"), (1, "a b c d e [End]")):
                    print(
                        k, 0, 0, 0, 0, 0, *([text] * len(WRITERS)), sep="\t", file=out
                    )
            target = {i: goal.encode().split() for i in range(2)}
            self.assertEqual(successes(job, target)["second"], {0})
            self.assertEqual(table(job, key)["second"][SIX], 1)


if __name__ == "__main__":
    unittest.main()
