"""Construct failures, successes and second-round changes at explicit positions."""

# ruff: file-ignore[pytest-unittest-assertion]  # stdlib

from __future__ import annotations

import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from random import Random

from ai.training.corpus.revisions.audit import Source
from ai.training.revisions.locations import (
    check_intervals,
    check_pages,
    explain,
    interval,
    replay,
    write,
)

# An old word at 6 gains its counterpart first. This makes the occurrence
# at 9 unambiguous and changes the next hidden position in round two.
X = (1, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 3)
Y = (*X[:-1], 0, 0, 0, 0, 3)
CHAIN = write.Task(0, 0, 1, X, Y, (10,), ((0, 0), (12, 16)), ())


class LocalTests(unittest.TestCase):
    """Expose errors in either direction of the inference."""

    def test_scoring_panel(self) -> None:
        """Use a second reading of the words to confirm masking and issue order."""
        x: list[str] = ["one", "two", "three", "city", "four", "five", "eight"]
        y = ["ten", *x]
        task = next(write.jobs(Source(15, 3, [tuple(x)], [tuple(y)]), "full"))
        self.assertEqual(task.queries, (3,))
        streams = check_pages.Inputs(
            iter([(task, list(replay.answer(task)))]),
            interval.decisions(task),
            iter([]),
        )
        [out] = check_pages.examine(
            check_pages.Article(15, [x]),
            check_pages.Article(3, [y]),
            streams,
            first=False,
            sampled=False,
        )
        self.assertEqual(out.category, "different")
        self.assertIn("seed", out.hits)
        self.assertNotIn("start", out.hits)
        leaked = task._replace(x=(1, 2, 3, 9, 4, 5, 6))
        with self.assertRaises(ValueError):  # ruff: ignore[pytest-unittest-raises-assertion]
            check_pages.check_words(leaked, x, y)

    def test_reversal(self) -> None:
        """The same observed assignments could produce a gain or a loss."""
        for targets in ({10}, {14}):
            result = explain.evaluate(CHAIN, 10, 14, 10, targets)
            self.assertEqual(result.nearest, explain.Witness(9, 9, 2, 14))
            self.assertEqual(result.changes, (explain.Witness(6, 6, 1, 14),))
            self.assertEqual(result.changes, result.restores)
            self.assertEqual(result.flips, result.changes)
        with self.assertRaises(ValueError):  # ruff: ignore[pytest-unittest-raises-assertion]
            explain.evaluate(CHAIN, 10, 14, 10, {10, 14})

    def test_dependent_return(self) -> None:
        """Removing one observed edge should block the later change."""
        history = replay.stages(CHAIN, "last")
        self.assertEqual(len(history), 3)
        self.assertEqual([replay.project(s, 10)[0] for s in history], [14, 14, 10])
        counter = replay.stages(CHAIN, "last", (6, 6))
        self.assertEqual(counter, [dict(CHAIN.seeds)])
        self.assertEqual(replay.stages(CHAIN, "last", (9, 9)), history[:2])

    def test_interval_depth(self) -> None:
        """Splitting the interval on 3 should then align a use of 2."""
        x = (1, 2, 3, 2, 0, 4)
        y = (1, 2, 3, 2, 2, 0, 4, 3)
        job = write.Task(0, 0, 1, x, y, (4,), (), ())
        initial = replay.ordered(x, y)
        result = interval.grow(job, initial, "interval")
        self.assertEqual(initial, {0: 0, 5: 6})
        self.assertEqual(result.first, {0: 0, 5: 6, 2: 2})
        self.assertEqual(result.last, result.first | {1: 1})
        self.assertEqual(result.rounds, 2)

    def test_order(self) -> None:
        """A crossing makes a false interval in either direction."""
        self.assertFalse(interval.within(CHAIN, {0: 16, 12: 0}))

    def test_rotation(self) -> None:
        """Leave both a seed and hidden slots intact."""
        self.assertEqual(replay.twisted((1, 0, 3, 4, 0, 5), {0: 2}), (5, 0, 3, 1, 0, 4))

    def test_missing(self) -> None:
        """An unassigned paragraph always abstains."""
        item = write.Task(3, -1, 0, X, (), (10,), (), ())
        self.assertEqual(
            next(replay.answer(item)).proposals, (-1,) * len(write.METHODS)
        )
        self.assertEqual(
            next(interval.decisions(item)).positions, (-1,) * len(interval.METHODS)
        )


def cases() -> list[write.Task]:
    """Use fixed draws only to exercise the implementation with repeated words."""
    rng = Random(873)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    tasks = [CHAIN, write.Task(3, -1, 0, X, (), (10,), (), ())]
    for n in range(350):
        x = (0, *rng.choices(range(10), k=17), 0)
        y = list(x)
        y.insert(rng.randrange(15), rng.randrange(10))
        if n % 2:
            rng.shuffle(y)
        if n % 3:
            y.append(10)
        ax, ay = Counter(x), Counter(y)
        seeds = tuple(
            (p, y.index(w)) for p, w in enumerate(x) if w and ax[w] == ay[w] == 1
        )
        queries = tuple(i for i, w in enumerate(x) if not w)
        tasks.append(write.Task(n, n, 0, x, tuple(y), queries, seeds, seeds[::2]))
    return tasks


@unittest.skipUnless(shutil.which("g++"), "C++20 required")
class EngineTests(unittest.TestCase):
    """Compare integer outputs for all methods and depths."""

    def test_independent(self) -> None:
        """Read only the local, masked writer input in both implementations."""
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            tasks = cases()
            with (work / "requests").open("w", encoding="ascii") as output:
                for item in tasks:
                    output.write(item.line())
            write.issue(work)
            for (task, replies), supplied in zip(
                replay.checked(work), tasks, strict=True
            ):
                self.assertEqual(task, supplied)
                self.assertEqual(replies, list(replay.answer(task)))
                self.assertEqual(
                    list(interval.decisions(task)), list(check_intervals.expected(task))
                )
                for reply, extra in zip(replies, interval.decisions(task), strict=True):
                    self.assertEqual(reply.proposals[4:6], extra.positions[:2])
