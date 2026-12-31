# ruff: file-ignore[pytest-unittest-assertion]
"""Check the two fast searches against direct enumeration, without a corpus."""

from __future__ import annotations

import subprocess
import unittest
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.revisions.movement.data import (
    Pieces,
    build,
    observations,
    pairs,
)
from ai.training.revisions.movement.frames import (
    END,
    START,
    VARIABLE,
    Frame,
    Rule,
    inventory,
    shape,
)
from ai.training.revisions.movement.oracle import discover

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.revisions.movement.data import Words


def sentence(i: int, a: str, b: str) -> str:
    """Use the shared six-column file representation."""
    return f"{i}\t{10 * i}\t{i - 1}\t{i}\t{a}\t{b}\n"


def rehearsal() -> str:
    """Include multi-site, recurring and unchanged evidence."""
    return "".join(
        [
            sentence(1, "a new Robert Gray", "an Robert Gray new"),
            sentence(2, "a new Gold", "an Gold new"),
            sentence(3, "a new Sea", "an Sea new"),
            sentence(4, "a new Mark", "an Mark new"),
            sentence(5, "a new Sky", "an Sky new"),
            sentence(6, "a new Past", "a new Past"),
            sentence(6, "a new Gem", "a new Gem"),
        ]
    )


def inputs() -> Iterator[str]:
    """Find old and new rows involving duplicates and ties."""
    rows = [
        " ".join(tokens)
        for length in range(1, 5)
        for tokens in product(("A", "b", ","), repeat=length)
    ]
    for i, (a, b) in enumerate(product(rows, repeat=2), start=1):
        yield sentence(i, a, b)
    rng = Random(78)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  Reproducible fixtures.
    for i in range(2000):
        a = rng.choices(
            (
                "red",
                "green",
                "Blue",
                "a",
                "b",
                "c",
                "d",
                "e",
                "the",
                "β",
                "23",
                ",",
                ".",
            ),
            k=rng.randrange(5, 25),
        )
        p, q, r = sorted(rng.sample(range(len(a) + 1), 3))
        b = a[:p] + a[q:r] + [","] * (i % 2) + a[p:q] + a[r:]
        yield sentence(i + 1, " ".join(a), " ".join(b))


def slow(frame: Frame, row: Words) -> Iterator[int]:
    """Test every displacement, including overlaps and edges."""
    given = (START, *row, END)
    parts = frame.pattern
    for i in range(len(given) - len(parts) + 1):
        if all(
            (shape(given[i + k]) if w in VARIABLE else given[i + k]) == w
            for k, w in enumerate(parts)
        ):
            yield i + len(frame.left) - 1


class Discovery(unittest.TestCase):
    """Require exact agreeing observations and direct witnesses."""

    root: ClassVar[Path]
    observer: ClassVar[Path]
    match: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the streaming scanner and alignment index once."""
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.observer = build(cls.root, "observe")
        cls.match = build(cls.root, "align")

    def observe(self, text: str) -> list[str]:
        """Read discovered movements."""
        result = subprocess.run(
            [self.observer], input=text, capture_output=True, text=True, check=True
        )
        return result.stdout.splitlines()

    def test_exhaustive(self) -> None:
        """Compare the maximally displaced Collections with an exhaustive oracle."""
        texts = list(inputs())
        expected = [e for pair in pairs(texts) for e in discover(pair)]
        actual = list(observations(self.observe("".join(texts))))
        self.assertGreater(len(expected), 500)
        self.assertEqual(expected, actual)

    def test_complete(self) -> None:
        """Reconstruction requires the entire exterior, including positions beyond the guard."""
        lead = "One day she saw the green bird outside"
        row = sentence(1, lead + " A B", lead + " B A") + sentence(
            2, lead + " A B", "Another" + lead[3:] + " B A"
        )
        whole = self.root / "complete"
        trial = subprocess.run(
            [self.observer, whole],
            input=row,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(len(trial.stdout.splitlines()), 2)
        (complete,) = observations(whole.read_text(encoding="utf-8").splitlines())
        self.assertEqual(complete.ref.page, 1)

    def test_locations(self) -> None:
        """Preserve exterior flanks, even when a change before them shifts an anchor."""
        src = sentence(
            71,
            "Blue walks up . In town Riem Ayo met us .",
            "The wind rises now . In town Ayo met Riem us .",
        )
        (item,) = observations(self.observe(src))
        self.assertEqual((item.i, item.j), (6, 7))
        self.assertEqual(item.parts.x, ("Riem",))
        self.assertEqual(item.parts.y, ("Ayo", "met"))
        self.assertEqual(item.parts.original_surround, item.parts.new)
        self.assertEqual(item.parts.original_order, item.parts.old)
        self.assertEqual(item.parts.facing, ("Ayo", "Riem", "met"))

    def test_variation(self) -> None:
        """Vary a previously observed Collection and match fresh spellings."""
        rules = list(inventory(self.observe(rehearsal())))
        marked = [e for e in rules if e.frame.pattern == ("a", "new", "_U")]
        (item,) = marked
        self.assertEqual(item.pages, 4)
        self.assertFalse(item.frame.literal)
        self.assertEqual(
            item.frame.placement(("a", "new", "Song"), 0).new, ("an", "Song", "new")
        )
        self.assertEqual(Rule.read(item.line()), item)
        self.assertEqual(sum("_L" in e.frame.pattern for e in rules), 0)

    def check_locations(self, rules: Iterable[Rule], corpus: str) -> None:
        """Compare all numerator and denominator positions independently."""
        items = list(rules)
        path = self.root / "rules"
        path.write_text("".join(r.line() + "\n" for r in items), encoding="utf-8")
        records = list(pairs(corpus.splitlines()))
        old = "".join(" ".join(p.old) + "\n" for p in records)
        query = subprocess.run(
            [self.match, "issue", path],
            input=old,
            capture_output=True,
            text=True,
            check=True,
        )
        total = subprocess.run(
            [self.match, "count", path],
            input=corpus,
            capture_output=True,
            text=True,
            check=True,
        )
        pages: defaultdict[int, set[int]] = defaultdict(set)
        count: Counter[int] = Counter()
        kept: defaultdict[int, set[int]] = defaultdict(set)
        for i, (line, p) in enumerate(
            zip(query.stdout.splitlines(), records, strict=True)
        ):
            k, *calls = map(int, line.split())
            self.assertEqual(k, i)
            expected = [
                (j, pos) for j, r in enumerate(items) for pos in slow(r.frame, p.old)
            ]
            for j, _ in expected:
                pages[j].add(p.ref.page)
                count[j] += 1
                if p.old == p.new:
                    kept[j].add(p.ref.page)
            self.assertEqual(
                sorted(zip(calls[::2], calls[1::2], strict=True)), expected
            )
        computed = [tuple(map(int, x.split())) for x in total.stdout.splitlines()]
        self.assertEqual(
            computed,
            [(len(pages[j]), count[j], len(kept[j])) for j in range(len(items))],
        )

    def test_spellings(self) -> None:
        """Check slot scope, page counts, Unicode and punctuation."""
        source = (
            rehearsal()
            + sentence(7, "a new Song", "absent")
            + sentence(7, "a new Song a new Song", "absent")
        )
        source += sentence(8, "a new ἕξ a new Iñés a new New-York", "other")
        rules = list(inventory(self.observe(rehearsal())))
        self.check_locations(rules, source)
        path = self.root / "rules"
        invalid = subprocess.run(
            [self.match, "issue", path],
            input=source,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(invalid.returncode, 0)

    def test_all_columns(self) -> None:
        """Check direct and reversed anchor directions, repeated values and empty rows."""
        rows = [" ".join(a) for a in product(("a", "b", "Z", "23", "Ü"), repeat=4)]
        texts = "".join(sentence(i // 5 + 1, v, "-") for i, v in enumerate(rows))
        patterns = product(("a", "b", "_L", "_U", "_D"), repeat=3)
        chosen = []
        for j, (a, b, c) in enumerate(patterns):
            p = Pieces((), (a,), (b,), (c,), (), (), (), ())
            f = Frame(
                (START,) if j % 2 else ("a",), (END,) if j % 3 == 0 else ("Z",), p
            )
            chosen.append(Rule(f, 1, 1, 1, 1, 1))
        self.check_locations(chosen, texts + sentence(501, "", "empty"))
