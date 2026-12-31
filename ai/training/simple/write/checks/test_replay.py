# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Use small corpora where all possible suffixes and gaps can be enumerated."""

from __future__ import annotations

import itertools
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.write.checks.replay import (
    Align,
    Choices,
    Claim,
    Pair,
    Votes,
    load,
    recount,
    save,
    screen,
)
from ai.training.simple.write.checks.report import (
    Panel,
    assess,
    digest,
    edge_kind,
    verify,
)

if TYPE_CHECKING:
    from ai.training.simple.write.checks.replay import Words


def brute(a: Words, t: Words) -> list[tuple[int, int]]:
    """Compare all exact contiguous endings and all tie-breaks directly."""
    chosen: list[tuple[int, int]] = []
    for n in range(1, len(t) + 1):
        previous_cut, previous_source = chosen[-1] if chosen else (0, 0)
        for width in range(min(len(a), n), 0, -1):
            matches = [
                (abs((i - previous_source) - (n - previous_cut)), abs(i - n), i)
                for i in range(width, len(a) + 1)
                if a[i - width : i] == t[n - width : n]
            ]
            if matches:
                chosen.append((n, min(matches)[2]))
                break
    return chosen


def pair(page: int, inside: str, target: str = "who grows slowly") -> Pair:
    """Create an omission bounded by two recurring Masses."""
    return Pair(
        page, tuple(f"who ( {inside} ) grows slowly".split()), tuple(target.split())
    )


def training() -> list[Pair]:
    """Two modal widths, one failed first exposure, an empty target and a final End."""
    return [
        pair(0, "likes to sing"),
        pair(1, "sings"),
        pair(2, "sings"),
        pair(3, "likes to sing"),
        pair(4, "gives advice", "who ( gives advice ) grows slowly"),
        pair(5, "is here", ""),
        Pair(6, ("who", "(", "runs", "well", ")", "sings"), ("who", "sings")),
    ]


class Prefix(unittest.TestCase):
    """Exercise incremental alignments including a preceding gap or a lost tie."""

    def test_exhaustive(self) -> None:
        """A repeated source spelling can match at many different offsets."""
        for length in range(6):
            for source in itertools.product("ab", repeat=length):
                observed = Align(source)
                for prompt in itertools.product("abc", repeat=4):
                    self.assertEqual(
                        list(observed.walk(iter(prompt))), brute(source, prompt)
                    )

    def test_missing(self) -> None:
        """A missing Mass resets width but keeps the preceding position for distance."""
        a = tuple("aqxaabc")
        t = tuple("xxbya")
        self.assertEqual(list(Align(a).walk(t)), [(1, 3), (2, 3), (3, 6), (5, 5)])

    def test_beyond(self) -> None:
        """Allow width 64 and exclude a wider interval or one leaving no landing word."""
        table = {("x", "y"): Votes()}
        for w, last, wanted in (
            (2, "z", True),
            (64, "z", True),
            (65, "z", False),
            (3, "", False),
        ):
            a = tuple("p" + "x" * (w - 1) + "y" + last)
            seen = list(Choices(table).eligible(Align(a), 1))
            self.assertEqual(seen, [(("x", "y"), 1 + w)] if wanted else [])

    def test_nearest(self) -> None:
        """An apparent success after a second identical edge is discarded."""
        e = Votes()
        c = Choices({("a", "b"): e})
        c.observe(Pair(0, tuple("pabxbde"), tuple("pde")))
        self.assertEqual((e.attempted, e.positive), (1, 0))


class Evidence(unittest.TestCase):
    """Check first exposure, support filters and the timing of a commitment."""

    def test_width(self) -> None:
        """A modal tie chooses the earliest successful training page."""
        rows = training()
        counts = recount(screen(rows), rows)
        expected = Votes(6, Counter({5: 2, 3: 2, 4: 1}), {"grows", "sings"})
        self.assertEqual(counts[("(", ")")], expected)
        with TemporaryDirectory() as root:
            f = Path(root) / "votes.json"
            save(counts, f)
            original = load(f)
        self.assertEqual(original, counts)
        self.assertEqual(original[("(", ")")].modal, 5)

    def test_controls(self) -> None:
        """Different training articles, distinct positive widths and a strict majority all matter."""
        self.assertFalse(Votes(3, Counter({3: 3})).keep())
        self.assertFalse(Votes(2, Counter({3: 1, 4: 1})).keep())
        self.assertFalse(Votes(6, Counter({3: 2, 4: 1})).keep())
        self.assertTrue(Votes(5, Counter({3: 2, 4: 1})).keep())

    def test_first_exposure(self) -> None:
        """Keep the first failure when there is a later success in the same article."""
        a = tuple("pabwqaqbyz")
        t = tuple("pxqyz")
        votes = Votes()
        c = Choices({("a", "b"): votes})
        c.observe(Pair(0, a, t))
        self.assertEqual((votes.attempted, votes.positive), (1, 0))

    def test_opaque_future(self) -> None:
        """An irreversible answer is available before the next token arrives."""
        rows = training()
        table = recount(screen(rows), rows)
        ask = Choices(table)
        supplied = iter(("who", "falls"))
        result = next(ask.issue(15, ("who", "(", "alone", ")", "waits"), supplied))
        self.assertEqual(next(supplied), "falls")
        self.assertEqual(result, Claim(15, 1, 1, 4, 5, 5, 6, 3, 1))

    def test_priority(self) -> None:
        """Number of positive pages, total exposure and earliest candidate index compete."""
        a = tuple("pxrzqk")
        first = Votes(5, Counter({2: 2, 4: 1}), {"k"})
        second = Votes(4, Counter({2: 2, 4: 1}), {"k"})
        choices = Choices({("x", "r"): first, ("x", "q"): second})
        self.assertEqual(next(choices.issue(0, a, ("p",))).d, 5)
        first.attempted = 4
        self.assertEqual(next(choices.issue(0, a, ("p",))).d, 3)
        second.widths[4] += 1
        self.assertEqual(next(choices.issue(0, a, ("p",))).d, 5)


class Scoring(unittest.TestCase):
    """Verify End, overshoot, real-token requirements and matched comparisons."""

    def test_end(self) -> None:
        """A matching short ending includes End in the same position."""
        row = Pair(0, tuple("pabk"), tuple("pk"))
        d = Claim(0, 1, 1, 3, 4, 3, 3, 2, 0)
        cases = assess(row, d)
        self.assertTrue(cases["move"].through)
        self.assertFalse(cases["move"].two)
        self.assertFalse(cases["available"].two)
        self.assertEqual(cases["fallback"], cases["copy"])
        stop = row._replace(target=("p",))
        self.assertFalse(assess(stop, d)["fixed"].next)
        self.assertTrue(assess(stop, d._replace(fixed=3))["fixed"].through)

    def test_lexical(self) -> None:
        """Keep tokens with a letter or number, even when punctuation differs."""
        row = Pair(0, tuple("pabk--,12em./n"), tuple("pk12em!n"))
        d = Claim(0, 1, 1, 3, 4, 3, 3, 2, 0)
        cases = assess(row, d)
        self.assertTrue(cases["move"].six)
        self.assertFalse(cases["move"].two)
        self.assertEqual(edge_kind(("1", "x")), "digit_edge")
        self.assertEqual(edge_kind(("(", "/")), "punctuation_edges")

    def test_partition(self) -> None:
        """No target length or title filters for selecting the first issue on a page."""
        rows = training()
        votes = recount(screen(rows), rows)
        choices = Choices(votes)
        panel = Panel(votes)
        line = pair(30, "sings")
        claims = {(30, c.cut): c for c in choices.issue(*line)}
        panel.observe(line, claims)
        self.assertFalse(claims)
        c = panel.groups["first_page"].summarize()
        self.assertEqual((c["move_two"], c["won_fixed"], c["lost_copy"]), (1, 1, 0))
        self.assertEqual(panel.broad["all"]["immediate_end"], 1)
        self.assertEqual(panel.broad["issued"]["two_absent"], 0)

    def test_comparison(self) -> None:
        """Reject a changed support count or an extra record."""
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            header = "\t".join(Claim._fields) + "\n"
            row = "1\t1\t2\t6\t3\t5\t7\t2\t0\n"
            a.write_text(header + row, encoding="utf-8")
            b.write_text(header + row, encoding="utf-8")
            self.assertEqual(len(verify(a, b)), 1)
            self.assertEqual(digest(a), digest(b))
            for malformed in (row + row, row.replace("\t7\t", "\t9\t"), ""):
                b.write_text(header + malformed, encoding="utf-8")
                with self.assertRaises(ValueError):
                    verify(a, b)
