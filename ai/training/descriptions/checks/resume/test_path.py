# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Compare the stopping calculation with literal continuation on and off the row."""

from __future__ import annotations

import itertools
import unittest

from ai.training.descriptions.checks.ledger import Answer, Page
from ai.training.descriptions.checks.resume.diagnose import least
from ai.training.descriptions.checks.resume.live import CAP, compare, follow, steps
from ai.training.descriptions.checks.resume.path import (
    WIDTHS,
    Stop,
    changes,
    direct,
    first,
    resume,
)
from ai.training.descriptions.checks.resume.routes import Route


def brute(y: tuple[str, ...], answers: tuple[Answer, ...], k: int) -> int | None:
    """Enumerate possible visits without storing earlier results."""
    if answers[k].matches(y[k:]):
        return 0
    values = []
    for j in range(k + 1, len(y) + 1):
        if answers[k].words[: j - k] != y[k:j]:
            continue
        value = brute(y, answers, j)
        if value is not None:
            values.append(1 + value)
    return min(values, default=None)


class TestPaths(unittest.TestCase):
    """Step through a tiny writer that may take different actions on any opening."""

    def test_all(self) -> None:
        """Check answers given each possible set of on-row proposals."""
        y = ("a", "b", "c")
        options = []
        for i in range(len(y) + 1):
            tail = y[i:]
            options.append(
                (
                    Answer("end", tail),
                    Answer("end", tail[:-1]),
                    Answer("end", (*tail, "extra")),
                    Answer("end", ("wrong",)),
                    Answer("pass", ()),
                    Answer("limit", tail),
                )
            )
        for answers in itertools.product(*options):
            proposals = {y[:i]: a for i, a in enumerate(answers)}
            old = direct(y, answers)
            self.assertEqual(
                least(old), [brute(y, answers, k) for k in range(len(y) + 1)]
            )
            for width in WIDTHS:
                for k, actual in enumerate(resume(old, width)):
                    # A real writer continues after a wrong word, too. This little
                    # one ends immediately at the first off-row request.
                    visible = y[:k]
                    while True:
                        reply = proposals.get(visible, Answer("end", ()))
                        visible += reply.words[:width]
                        if len(reply.words) < width:
                            break
                    full = Answer(reply.state, visible[k:])
                    expected = first(y, k, full)
                    self.assertEqual(actual[:2], expected[:2])
                    self.assertEqual(actual.exact(), full.matches(y[k:]))
                    self.assertEqual(actual.calls, 1 + (actual.through - k) // width)

    def test_changes(self) -> None:
        """An early stop or extra word at a boundary can be revised."""
        y = ("a", "b")
        starts = (
            Answer("end", ("a",)),
            Answer("end", ("b", "extra")),
            Answer("end", ()),
        )
        stops = direct(y, starts)
        self.assertEqual(least(stops), [2, 1, 0])
        self.assertEqual(
            stops, [Stop(1, "early"), Stop(2, "overlong"), Stop(2, "exact")]
        )
        self.assertEqual(resume(stops, 1)[0], Stop(2, "exact", 3))
        self.assertEqual(resume(stops, 2)[0], Stop(1, "early"))
        self.assertEqual(
            [(name, k) for name, k, _, _ in changes(starts, stops)],
            [("after_one", 1), ("after_one", 2), ("after_start", 1)],
        )
        self.assertEqual(first(y, 0, Answer("pass", ())), Stop(0, "pass"))
        self.assertEqual(first(y, 0, Answer("limit", y)), Stop(2, "limit"))
        with self.assertRaises(ValueError):
            resume(stops, 0)
        with self.assertRaises(ValueError):
            direct(y, starts[:-1])

    def test_trace_after_error(self) -> None:
        """An incorrect word is still sent back to the live writer."""
        page = Page(0, ("p",), ("a", "b"), "present", "clear")
        fixed = [Answer("end", page.label), Answer("end", ("x",)), Answer("end", ())]
        agenda = Route("mix", "start", "next")
        log = []

        def ask(role: str, known: tuple[str, ...]) -> Answer:
            log.append((role, known))
            if known == ():
                return fixed[0]
            if known == ("a",):
                return fixed[1]
            return Answer("end", ())

        issued = [a for _, a in steps(agenda, 1, ask)]
        self.assertEqual(log[-1], ("next", ("a", "x")))
        row = compare(page, issued, fixed, 1)
        self.assertEqual(
            (row["on"], row["off"], row["exact"], row["direct"]), (2, 1, 0, 1)
        )
        with self.assertRaises(ValueError):
            follow(page, issued[:-1], fixed, 1)
        with self.assertRaises(ValueError):
            follow(page, [fixed[-1]], fixed, 1)

    def test_trace_cap(self) -> None:
        """Even an off-row writer that never chooses End must finish the test."""
        page = Page(0, ("p",), ("a",), "present", "clear")
        agenda = Route("mix", "start", "next")
        repeated = Answer("end", ("z", "z", "z"))
        issued = [a for _, a in steps(agenda, 3, lambda *_: repeated)]
        result = follow(page, issued, [repeated], 3)
        self.assertEqual(len(result.words), CAP)
        self.assertEqual(result.state, "limit")
