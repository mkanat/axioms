# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check reversal controls, source mapping, title agreement and partner assignments."""

from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.combined.checks.consistency import compare_routes
from ai.training.prose.combined.checks.direction import Proposal, contains, pairs
from ai.training.prose.combined.checks.fixture import save
from ai.training.prose.combined.checks.run import Trial
from ai.training.prose.combined.checks.titles import Displays, Exchange, strength


class Alternates(unittest.TestCase):
    """Use only artificial labels and spelling IDs, without language data."""

    def test_reversals(self) -> None:
        """Require complete earlier occurrences, including correct alignment in bytes."""
        sentence = pack("<7I", 1, 2, 3, 0, 4, 3, 2)
        target = pack("<2I", 3, 2)
        self.assertTrue(contains(sentence, target, 0, 7))
        self.assertFalse(contains(sentence, target, 0, 6))
        self.assertFalse(contains(b"x" + sentence, target, 0, 8))

    def test_condition(self) -> None:
        """A matched opposite-order case must use a different article and unused control."""
        p = Proposal(
            "joint",
            1,
            50,
            6,
            letter_x=True,
            letter_y=False,
            known_x=False,
            known_y=True,
            seen_before=False,
            seen_earlier=False,
            in_training=False,
            previous=(6, 10),
            actual=6,
        )
        local = replace(p, x=51, previous=(7, 11))
        wrong = replace(local, x=52, page=2, known_x=True)
        control = replace(local, x=53, page=3)
        another = replace(p, x=54)
        self.assertEqual(
            list(pairs([p, local, wrong, control, another], "ending")), [(p, control)]
        )
        self.assertEqual(replace(local, seen_before=True).where, "article")
        self.assertEqual(replace(local, in_training=True).where, "training")

    def test_destination(self) -> None:
        """A shared title can be supported in one group, opposite groups, or both."""
        self.assertEqual(strength({}, {}), 0)
        self.assertEqual(strength({1: 3}, {2: 3}), 0)
        self.assertEqual(strength({1: 2}, {1: 2}), 1)
        self.assertEqual(strength({1: 1, 2: 3}, {1: 2}), 2)
        self.assertEqual(strength({1: 3}, {1: 3}), 3)

    def test_matches(self) -> None:
        """Check packed articles, repeated displays and preservation of overlap."""
        with TemporaryDirectory() as tmp:
            t = Trial("dev", pilot=True, base=Path(tmp))
            save(
                t.work / "title.requests",
                [4, 2, *[x for i in range(1, 5) for x in (i, 6, 0, 0, 0)], 5, 8],
            )
            entries = [
                (i << 32) | (k << 1) | part
                for i, k, part in (
                    (1, 6, 0),
                    (1, 6, 1),
                    (1, 6, 1),
                    (2, 6, 0),
                    (3, 7, 0),
                    (4, 7, 0),
                )
            ]
            (t.work / "title.matches").write_bytes(
                pack("<10Q", *entries, 0, 38590, 6, 6)
            )
            d = Displays(t)
            self.assertEqual(d.exclude, {5, 8})
            self.assertEqual(d.level(1, 2), 2)
            self.assertEqual(d.level(3, 4), 1)
            self.assertEqual(d.level(1, 4), 0)
            a = Exchange(1, 1, 5, "rest", 1, 2, eligible=True, exact=False, clear=True)
            b = Exchange(2, 2, 8, "rest", 3, 4, eligible=True, exact=True, clear=False)
            self.assertEqual(d.stratum(a), d.stratum(b))
            self.assertTrue(d.swap(a, b, shared=True))
            self.assertFalse(d.swap(a, b, shared=False))
            self.assertFalse(d.swap(a, replace(b, donor=5), shared=True))
            self.assertEqual(list(d.pairs([a, b], shared=True)), [(a, b)])

    def test_actions(self) -> None:
        """Collapse only the two literal actions and detect a changed source byte."""
        with TemporaryDirectory() as tmp:
            t = Trial("dev", base=Path(tmp))
            t.work.mkdir(parents=True)
            (t.work / "routes").write_bytes(pack("<HBBHBB", 0, 0, 0, 300, 8, 2))
            (t.base / "dev.next.decisions").write_bytes(bytes([1]))
            (t.base / "dev.six.decisions").write_bytes(bytes([8]))
            self.assertEqual(compare_routes(t, t.base), 1)
            (t.base / "dev.six.decisions").write_bytes(bytes([7]))
            with self.assertRaisesRegex(ValueError, "Decision code difference"):
                compare_routes(t, t.base)
