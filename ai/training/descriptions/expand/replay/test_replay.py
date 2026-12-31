# ruff: file-ignore[pytest-unittest-assertion]
"""Replay every recorded field on invented training rows and openings."""

from __future__ import annotations

import random
import subprocess
import unittest
from array import array
from itertools import accumulate, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.descriptions.expand.ledger import MISSING, read
from ai.training.descriptions.expand.replay.direct import replay
from ai.training.descriptions.expand.run import build

if TYPE_CHECKING:
    from ai.training.descriptions.expand.replay.direct import Articles, Row


def invented_index(path: Path, rows: list[Row], maximum: int) -> None:
    """Prepare a sorted witness table for tests on small invented rows."""
    # Hand the C++ reader a tiny sorted position table. The reference
    # reader instead uses the original per-article tuples.
    path.mkdir()
    words = [0, 0]
    offsets = [2]
    counts = [0] * (maximum + 1)
    entries = []
    for row in rows:
        for i, w in enumerate(row):
            counts[w] += 1
            entries.append((row[i:], len(words)))
            words.append(w)
        words.append(0)
        offsets.append(len(words))
    for file, items in (
        ("sites", [i for _, i in sorted(entries)]),
        ("counts", list(accumulate(counts, initial=0))),
        ("starts", offsets),
        ("text", words),
    ):
        (path / file).write_bytes(array("I", items).tobytes())


def _sample() -> tuple[Articles, Articles]:
    # Seeded random generation is only for test inputs.
    rng = random.Random(351647)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible test data

    def row(stop: int) -> Row:
        return tuple(rng.choices((1, 2, 3, 4, 5), k=rng.randint(1, stop)))

    training = [(row(9), row(21)) for _ in range(35)]
    examples = []
    for _ in range(180):
        d, p = rng.choice(training)
        if rng.randrange(3):
            a, b = sorted(rng.sample(range(len(d) + 1), 2))
            d = (*d[:a], *row(8), *d[b:])
        if rng.randrange(2):
            p = row(13)
        examples.append((d, p[: rng.randrange(len(p) + 1)]))
    return training, examples


class TestReplay(unittest.TestCase):
    """Require agreement on all 21 methods, including controls and ties."""

    binary: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the actual writer once in an isolated workspace."""
        root = (
            Path(__file__).resolve().parents[5]
            / "tmp"
            / "symbols"
            / "descriptions"
            / "expand"
            / "replay"
        )
        root.mkdir(parents=True, exist_ok=True)
        work = Path(cls.enterClassContext(TemporaryDirectory(dir=root)))
        cls.binary = build("write", work)

    def _check(self, rows: Articles, examples: Articles) -> None:
        """Run both exact and masked searches without any author's future text."""
        with TemporaryDirectory(dir=self.binary.parent) as work:
            folder = Path(work)
            maximum = max(w for d, p in rows for w in (*d, *p))
            invented_index(folder / "short", [d for d, _ in rows], maximum)
            invented_index(folder / "source", [p for _, p in rows], maximum)
            source = folder / "input"
            result = folder / "out"
            with source.open("w", encoding="ascii") as out:
                for i, (d, p) in enumerate(examples):
                    print(i, len(d), len(p), *d, *p, file=out)
            for mask in (False, True):
                subprocess.run(
                    [self.binary, folder, source, result, "masked" if mask else "kept"],
                    stdout=subprocess.DEVNULL,
                    check=True,
                )
                for i, ((d, p), received) in enumerate(
                    zip(examples, read(result), strict=True)
                ):
                    expected = replay(rows, i, d, p, mask=mask)
                    context = (i, d, p, mask)
                    self.assertEqual(received[:5], expected[:5], context)
                    self.assertEqual(
                        received.proposals.keys(), expected.proposals.keys(), context
                    )
                    for method, value in expected.proposals.items():
                        self.assertEqual(
                            received.proposals[method], value, (method, *context)
                        )

    def test_same_position(self) -> None:
        """Two different fillers reappear twice. Stop inside the longer insertion."""
        rows = [
            ((), ()),
            ((1, 2, 3), (4, 8, 2, 7, 7, 2, 10)),
            ((1, 5, 3), (4, 8, 5, 7, 7, 5, 10)),
            ((1, 6, 6, 3), (4, 8, 6, 6, 7, 7, 6, 6, 10)),
        ]
        given = (1, 91, 92, 3)
        after = (4, 8, 91, 92, 7, 7, 91, 92, 10)
        self._check(rows, [(given, after[:i]) for i in range(len(after) + 1)])
        records = replay(rows, 0, given, after[:3], mask=True).proposals
        before = records["reciprocal"]
        self.assertEqual(before.response, (92, 7, 7, 91, 92, 10))
        self.assertEqual((before.sites, before.votes, before.varied), (3, 3, 1))
        self.assertEqual((before.earlier, before.position), (1, 0))
        self.assertEqual(records["fixed_reciprocal"].response, (7, 7, 2, 10, 0, 0))

    def test_homogeneous(self) -> None:
        """Inspect every short spelling and opening over two overlapping alphabets."""
        given = [d for n in range(1, 4) for d in product((1, 2), repeat=n)]
        seen = [p for k in range(4) for p in product((1, 2, 9), repeat=k)]
        rows = [(d, (*d, *d)) for d in given[::2]]
        rows.extend([((1, 2), (2, 1)), ((1, 2), (2, 1, 3)), ((1, 1, 1, 1), (1, 1, 1))])
        self._check(rows, list(product(given, seen)))

    def test_different_widths(self) -> None:
        """Cover different widths, duplicated syllables, displaced cuts and ties."""
        self._check(*_sample())

    def test_limits(self) -> None:
        """Include the 42-position search limit, exact End and explicit abstention."""
        shared = (3,) * 42
        paragraphs = [
            ((1,), (1, *shared, 8, 5, 3, 2, 1, 7)),
            ((2,), (2, *shared, 1, 2, 3, 4, 5, 6, 7)),
            ((2,), (2, *shared, 1, 2, 3, 4, 5, 6, 8)),
            ((3, 4, 5, 6, 7, 8, 9), (9, 9)),
        ]
        examples = [
            ((1,), (1, *shared)),
            ((1,), (1, *shared, 8, 5, 3, 2, 1, 7)),
            ((500,), (500,) * 9),
            ((3, 4), (9, 9)),
            ((3, 8), (8,) * 8),
            ((3,), (9,) * 7),
        ]
        self._check(paragraphs, examples)
        at_limit = replay(paragraphs, 0, *examples[0], mask=False)
        self.assertEqual(at_limit.proposals["plain"].suffix, 42)
        self.assertEqual(at_limit.proposals["plain"].response, (1, 2, 3, 4, 5, 6))
        no_support = replay(paragraphs, 2, *examples[2], mask=False)
        self.assertEqual(no_support.proposals["plain"].response, (MISSING,) * 6)

    def test_common_ranges(self) -> None:
        """Repeat the same long posting list and include a tie on a later column."""
        training = [((i % 4 + 1,), (1, 2, i % 2 + 4)) for i in range(1024)]
        queries = [((1,), (1,)), ((1,), (9, 1)), ((9,), (1, 2)), ((3,), (1,))]
        self._check(training, queries)

    def test_interval_limits(self) -> None:
        """Allow six exchanged Masses but reject seven at either end of a change."""
        # The two rows have only the same outside pair.
        short = (2,) * 6
        long = (2,) * 7
        rows = [
            ((1, *long, 3), (9, *long, 4)),
            ((1, *short, 3), (9, *short, 5)),
        ]
        given = (1, *(7,) * 6, 3)
        wider = (1, *(7,) * 7, 3)
        self._check(rows, [(given, (9,)), (wider, (9,))])
        hit = replay(rows, 0, given, (9,), mask=True)
        self.assertEqual(hit.n_sites, 1)
        self.assertEqual(hit.proposals["forward"].response, (7,) * 6)
        self.assertEqual(replay(rows, 1, wider, (9,), mask=True).n_sites, 0)

    def test_alignment_limit(self) -> None:
        """A displaced whole word can agree eight steps later, but no farther."""
        rows = [((1,), (*(4,) * 8, 10, 11, 5)), ((2,), (*(4,) * 9, 10, 11, 5))]
        opening = (10, 11)
        self._check(rows, [((i,), opening) for i in (1, 2)])
        allowed = replay(rows, 0, (1,), opening, mask=False)
        blocked = replay(rows, 1, (2,), opening, mask=False)
        self.assertEqual(allowed.proposals["aligned"].cut, 10)
        self.assertEqual(blocked.proposals["aligned"].cut, 2)
        self.assertEqual(blocked.proposals["plain"].cut, 10)

    def test_order(self) -> None:
        """An equal vote chooses by first physical site, even in reversed order."""
        rows = [((1, 2), (7, 8, i)) for i in (5, 4, 3)]
        prompt = ((1, 2), (7,))
        for articles in (rows, rows[::-1]):
            self._check(articles, [prompt])
            votes = replay(articles, 0, *prompt, mask=False)
            for method in ("column", "plain", "description_col", "aligned"):
                answer = votes.proposals[method]
                self.assertEqual((answer.tied, answer.donor), (1, 0))
                self.assertEqual(answer.response[:2], articles[0][1][1:])

    def test_late_control(self) -> None:
        """A choice before an exchange can lose the vote after that same exchange."""
        rows = [
            ((1, 3), (7, 5)),
            ((1, 4), (7, 4)),
            ((1, 9), (7, 9)),
        ]
        prompt = ((1, 55), (7,))
        self._check(rows, [prompt])
        votes = replay(rows, 0, *prompt, mask=False).proposals
        self.assertEqual(votes["late"].response[:2], (5, 0))
        self.assertEqual(votes["forward"].response[:2], (55, 0))
        self.assertEqual(votes["confirmed"].response[:2], (55, 0))

    def test_two_decisions(self) -> None:
        """Several distinct sixes can support the same first word."""
        rows = [
            ((1,), (4, 2, 9)),
            ((1,), (4, 2, 9)),
            ((1,), (4, 3, 1)),
            ((1,), (4, 3, 2)),
            ((1,), (4, 3, 3)),
        ]
        prompt = ((1,), (4,))
        self._check(rows, [prompt])
        votes = replay(rows, 0, *prompt, mask=False).proposals
        self.assertEqual(votes["plain"].response[:2], (2, 9))
        self.assertEqual(votes["column"].response[:2], (3, 1))
        self.assertEqual(votes["aligned_col"].votes, 3)
