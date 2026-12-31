# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the indexed searches against all substrings of a separate tiny corpus."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from collections import Counter
from functools import cache
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.continue_text import Writer
from ai.training.prose.free.reading.material import Answer
from ai.training.prose.free.sample import Opening
from ai.training.prose.free.sources.origins import (
    Move,
    events,
    origins,
    return_six,
    shift,
)
from ai.training.prose.free.sources.passages import partition, periodic, windows
from ai.training.prose.free.sources.records import Match, Row, Step, Trace, steps
from ai.training.prose.free.sources.restart import bounds, case
from ai.training.prose.free.sources.routes import IMPOSSIBLE, Costs, costs
from ai.training.prose.free.sources.run import SCRATCH
from ai.training.prose.literal.test_literal import prepare
from ai.training.prose.prepare import encoded, vocabulary
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from ai.training.prose.free.reading.material import Words

ABSENT = Match(0, 0, 0)
EMPTY = Row(ABSENT, ABSENT, ABSENT)


class Dictionary(NamedTuple):
    """Every nonempty interval and the subset touching End."""

    seen: set[Words]
    terminal: set[Words]

    @classmethod
    def build(cls, rows: list[Words], *, end: bool = True) -> Dictionary:
        """List even the shortest pieces without consulting any index."""
        seen = set()
        terminal = set()
        for row in rows:
            for i in range(len(row)):
                if end:
                    terminal.add(row[i:])
                seen.update(row[i:j] for j in range(i + 1, len(row) + 1))
        return cls(seen, terminal)

    def lookup(self, text: Words) -> tuple[int, int]:
        """Measure both kinds of maximum width by direct search."""
        w = t = 0
        for k in range(1, len(text) + 1):
            if text[-k:] in self.seen:
                w = k
            if text[-k:] in self.terminal:
                t = k
        return w, t


def minimum(body: Words, seen: set[Words]) -> int | None:
    """Compare the greedy partition to every possible final piece at every length."""
    cost = [0]
    for k in range(1, len(body) + 1):
        values = [cost[i] + 1 for i in range(k) if body[i:k] in seen]
        if not values:
            return None
        cost.append(min(values))
    return cost[-1]


def ordered(body: Words, train: set[Words], article: set[Words]) -> Costs:
    """Enumerate every ordered split, including empty blocks in the source order."""

    @cache
    def best(i: int, order: str) -> int:
        if i == len(body):
            return 0
        if not order:
            return IMPOSSIBLE
        source = train if order[0] == "T" else article
        n = best(i, order[1:])
        for j in range(i + 1, len(body) + 1):
            if body[i:j] in source:
                n = min(n, 1 + best(j, order))
        return n

    k = minimum(body, train | article)
    return Costs(
        IMPOSSIBLE if k is None else k,
        *(best(0, order) for order in ("T", "A", "TA", "AT", "TAT", "ATA")),
    )


class Fixture(NamedTuple):
    """Fixture with one hidden suffix and another article to exclude."""

    train: Dictionary
    earlier: Dictionary
    prefix: Dictionary
    prompt: Words
    bodies: list[Words]


def fixture(root: Path) -> Fixture:
    """Use both common and rare endings, article and paragraph boundaries and OOVs."""
    train = ["a b c d", "a b c e", "a b c d z", "d z z", "d a b c", "d"]
    local = ["hidden", "x y a b", "c x y", "y a b c hidden", "hidden"]
    prepare(root, train, [0, 0, 1, 1, 1, 2])
    folder = root / "prose" / "dev"
    folder.mkdir()
    ids = vocabulary(root / "links" / "index")
    encoded(local, ids, folder)
    (folder / "pages").write_bytes(array("I", [0, 1, 1, 1, 1]).tobytes())

    def spell(s: str) -> Words:
        return tuple(ids[w] for w in s.split())

    training = Dictionary.build([spell(s) for s in train])
    earlier = Dictionary.build([spell(s) for s in local[1:3]])
    prompt = spell(local[3])[:4]
    prefix = Dictionary.build([prompt], end=False)
    alphabet = spell("a b c d z x y hidden")
    bodies = [b for k in range(4) for b in product(alphabet, repeat=k)]
    bodies.extend([spell("d a b c d z"), spell("c x y a b x y a b c d")])
    with (root / "bodies").open("w", encoding="ascii") as out:
        print(3, len(prompt), len(bodies), file=out)
        for body in bodies:
            print(len(body), *body, file=out)
    return Fixture(training, earlier, prefix, prompt, bodies)


def align(root: Path) -> None:
    """Build a real catalog for this fixture with a small common-ending threshold."""
    catalog = root / "prose" / "literal" / "catalog"
    catalog.mkdir(parents=True)
    build = compile_program("literal/catalog", root / "commands")
    subprocess.run([build, root, catalog, "1", "2"], check=True, capture_output=True)
    binary = compile_program("free/sources/align", root)
    subprocess.run([binary, root, "dev", root / "bodies", root / "matches"], check=True)


class Searches(unittest.TestCase):
    """Independent verification of the corpus and interval searches."""

    def verify(self, root: Path, fixture: Fixture) -> None:
        """Compare all reported widths, terminal widths and partition counts."""
        train, earlier, prefix, prompt, bodies = fixture
        known = train.seen | earlier.seen | prefix.seen
        with (root / "matches").open("rb") as stream:
            start = Row.load(stream)
            self.assertEqual(
                (start.train.width, start.train.terminal), train.lookup(prompt)
            )
            for body in bodies:
                rows = (start, *(Row.load(stream) for _ in body))
                for k, row in enumerate(rows[1:], start=1):
                    found = tuple((m.width, m.terminal) for m in row)
                    wanted = (
                        train.lookup(prompt + body[:k]),
                        earlier.lookup(body[:k]),
                        prefix.lookup(body[:k]),
                    )
                    self.assertEqual(found, wanted)
                pieces = partition(rows, len(body))
                self.assertEqual(
                    len(pieces) if pieces is not None else None, minimum(body, known)
                )
                self.assertEqual(
                    costs(rows)[-1],
                    ordered(body, train.seen, earlier.seen | prefix.seen),
                )
            self.assertFalse(stream.read(1))

    def test_complete_search(self) -> None:
        """Search even strings made of hidden, unknown and repeated Masses."""
        SCRATCH.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=SCRATCH) as tmp:
            root = Path(tmp)
            data = fixture(root)
            align(root)
            self.verify(root, data)

    def test_departures(self) -> None:
        """Losing a word of the attachment can precede losing a whole-body witness."""
        t = Trace(
            Answer((1, 2, 3), "End"),
            (),
            (
                Row(Match(3, 4, 0), ABSENT, ABSENT),
                Row(Match(3, 5, 0), Match(1, 3, 0), ABSENT),
                Row(Match(1, 8, 1), Match(2, 4, 0), ABSENT),
                Row(Match(2, 9, 0), Match(1, 8, 0), ABSENT),
            ),
        )
        self.assertEqual(
            list(events(t)), [("lost_width", 1), ("left_train", 2), ("left_all", 3)]
        )
        stop = Trace(Answer((), "End"), (), t.rows[:1])
        self.assertEqual(list(events(stop)), [("lost_at_end", 1)])
        with self.assertRaises(ValueError):
            stop.validate("one1")

    def test_necessity(self) -> None:
        """Force a return with exclusive spellings, then permit a longer route."""
        t = Row(Match(1, 2, 0), ABSENT, ABSENT)
        a = Row(ABSENT, ABSENT, Match(1, 2, 0))
        result = costs((EMPTY, t, a, t))[-1]
        self.assertEqual(result.tat, 3)
        self.assertEqual(result.ata, IMPOSSIBLE)
        shared = Row(Match(1, 2, 0), ABSENT, Match(1, 3, 0))
        pair = Row(Match(1, 2, 0), ABSENT, Match(2, 4, 0))
        result = costs((EMPTY, t, shared, pair, t))[-1]
        self.assertEqual((result.best, result.t), (3, 4))
        self.assertTrue(result.needs_return(result.best))
        self.assertFalse(result.needs_both(4))

    def test_restart(self) -> None:
        """A positive-width start alone need not suffice to keep its full attachment."""
        self.assertEqual(bounds(tuple(range(2, 9))), (True, True, True))
        self.assertEqual(bounds((2, 2, 3, 4, 5, 6, 7)), (False, True, True))
        self.assertEqual(bounds((2,) * 7), (False, False, True))
        self.assertEqual(bounds(tuple(range(7))), (False, False, False))
        self.assertEqual(bounds((*range(2, 9), *range(2, 8))), (False, True, True))
        with self.assertRaises(ValueError):
            bounds((2, 3, 4, 7, 8, 9, 10))

    def test_same_cut(self) -> None:
        """Reconcile two event records when the new origin is just before End."""
        event = {"page": "1", "cut": "19", "row": "2", "clear": "1", "source": "rest"}
        chain = {"page": "1", "row": "2", "visible": "3", "combined_whole_6": "6.4"}
        point = case(event, chain, 21, 31)
        self.assertEqual(
            (point.n, point.pos, point.available, point.exact), (25, 30, 0, 0)
        )
        with self.assertRaises(ValueError):
            case(event, chain, 21, 30)

    def test_echo(self) -> None:
        """Require a finished occurrence even when a repeat crosses the prompt cut."""
        a = Answer((1, 2, 3, 4, 5, 6, 1), "End")
        t = Trace(a, (), (EMPTY,) * 8)
        self.assertEqual(windows((1,), t)["fresh"], 2)
        self.assertEqual(windows((2, 3, 4, 5, 6), t)["echo_only"], 1)
        repeat = Trace(Answer((1,) * 12, "limit"), (), (EMPTY,) * 13)
        self.assertEqual(windows((2,), repeat)["echo_only"], 1)
        self.assertEqual(windows((2,), repeat)["fresh"], 6)

    def test_period(self) -> None:
        """A direct overlapping repeat can first reach beyond a full visible six."""
        prompt = (1, 2, 3, 4, 5, 6)
        self.assertFalse(periodic(prompt, prompt))
        self.assertTrue(periodic(prompt, (*prompt, 1)))
        self.assertFalse(periodic(prompt, (*prompt, 2)))
        self.assertFalse(periodic((1, 2, 3), (1, 2, 3) * 4))
        rows = tuple(Row(ABSENT, ABSENT, Match(i, 100, 0)) for i in range(7))
        draft = Trace(Answer((*prompt, 1), "End"), (), (*rows, EMPTY))
        counts = windows(prompt, draft)
        self.assertEqual(
            (counts["seen"], counts["echo_only"], counts["fresh"]), (1, 1, 0)
        )

    def test_boundaries(self) -> None:
        """The same numeric displacement across a paragraph End is a different site."""
        train = memoryview(array("I", [0, 0, 9, 1, 0, 3, 4, 5, 0]))
        log = (
            Step(0, "confirmed", 2, 1, 1),
            Step(1, "earlier", 0, 1, 2),
            Step(3, "one", 5, 1, 2),
        )
        t = Trace(Answer((1, 2, 3, 4), "End"), log, (EMPTY,) * 5)
        c: Counter[str] = Counter()
        origins(c, train, t)
        self.assertEqual((c["changed_site"], c["unrecorded"], c["back"]), (1, 1, 0))

    def test_shift(self) -> None:
        """Require a whole X, sufficient text on both sides and the right shift sign."""
        raw = tuple(range(1, 16))
        m = Move(20, 5, (92, 93), (6,), raw[6:], 7, complete=True, source=raw)
        c: Counter[str] = Counter()
        shift(c, m, 6, raw[:5] + m.x + raw[6:])
        shift(c, m, 6, raw[:5] + m.x + raw[7:])
        shift(c, m, 6, (*raw[:5], 92))
        shift(c, m, 6, raw[:5] + m.x)
        self.assertEqual((c["n"], c["complete_x"], c["paired"]), (4, 3, 2))
        self.assertEqual((c["match_left"], c["match_right"]), (1, 1))
        self.assertEqual(return_six(raw[:7], (0, *raw[1:])), (1, 1))
        self.assertEqual(return_six(raw[:6], (0, *raw[1:])), (0, 0))

    def test_records(self) -> None:
        """An uncommitted suffix of the proposal cannot count as actual output."""
        q = Opening(1, 1, 1, 1)
        a = Answer((5,), "End")
        w = Writer("one1", "one_col", 1)
        raw = "1\t0\tone_col\t2\t1\t1\t1\t1\t5 6 0\n1\t1\tone_col\t5\t2\t1\t1\t1\t0\n"
        self.assertEqual(len(steps(StringIO(raw), q, a, w)), 2)
        with self.assertRaises(ValueError):
            steps(StringIO(raw), q, Answer((5, 6), "End"), w)
