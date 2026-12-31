# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the independent replay, absent pairs, voting controls and paired counts."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.prose.returns.checks.direct import (
    DECISION,
    PAIR,
    RULES,
    Ballot,
    Pair,
    Site,
    Vocabulary,
    ballot,
    find,
    spelled,
)
from ai.training.prose.returns.checks.grouping import choose, option
from ai.training.prose.returns.checks.measure import Paired, Reference
from ai.training.prose.returns.checks.preflight import classes, mapped, train
from ai.training.prose.returns.checks.replay import Tables, Text, audit, request_check

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.prose.returns.checks.direct import Words


def numbers(path: Path, values: Iterable[int], code: str = "I") -> None:
    """Write native unsigned integers on the little-endian test host."""
    path.write_bytes(array(code, values).tobytes())


def vocab(rare: set[int]) -> Vocabulary:
    """Make all nonzero symbols alphabetic and distinguish only selected ones."""
    return Vocabulary(bytes([0] + [1] * 31), bytes(i in rare for i in range(32)))


class Direct(unittest.TestCase):
    """Exercise unequal lengths and clipping using the verifier alone."""

    def test_threshold(self) -> None:
        """Require strictly less than one use per 3,100 positions."""
        self.assertEqual(
            classes((0, 0, 1, 3, 6200), bytes([0, 1, 1, 1, 1, 0])),
            bytes([0, 1, 0, 0, 1, 0]),
        )

    def test_splice(self) -> None:
        """Move a two-token X and read the donor's remaining words after Y."""
        d = Site(2, 11, (7, 10, 13), (9, 10, 20), 6)
        x = (7, 11, 12, 13)
        choices = list(find(vocab({10, 11}), x, d))
        self.assertEqual(choices, [Pair(2, 11, 1, 7, 1, 1, 2, 1, 1, 3)])
        self.assertEqual(
            spelled(ballot(d, choices, "joined").key, x), (9, 11, 12, 20, 0, 0)
        )
        self.assertFalse(list(find(vocab({10, 11}), x[:-1], d)))
        self.assertFalse(list(find(vocab({10, 11}), x, d._replace(following=(9,)))))

    def test_clipped(self) -> None:
        """Insist on a complete second Y despite only the first word of X fitting."""
        v = vocab({5, 7})
        d = Site(4, 50, (1, 2, 3, 4, 5), (9, 9, 9, 9, 9, 1, 2, 3, 4, 5), 43)
        x = (6, 7)
        choices = list(find(v, x, d))
        self.assertEqual(choices, [Pair(4, 50, 0, 43, 0, 0, 2, 5, 5, 3)])
        self.assertEqual(
            spelled(ballot(d, choices, "joined").key, x), (9, 9, 9, 9, 9, 6)
        )
        self.assertFalse(list(find(v, x, d._replace(following=d.following[:-1]))))

    def test_ties(self) -> None:
        """An earlier return wins at a tied rank even when the prior use is later."""
        d = Site(4, 50, (1, 2, 3, 4, 5), (6, 7, 8, 9), 43)
        first = Pair(4, 50, 0, 43, 1, 1, 1, 1, 1, 0)
        second = first._replace(y=44, x=2, h=0)
        joined = first._replace(y=45, x=3, h=2, flags=2)
        self.assertEqual(ballot(d, [first, second, joined], "joined").pair, joined)
        decision = ballot(d, [first, second, joined], "ends")
        self.assertTrue(decision.ambiguous)
        self.assertEqual(decision.pair, second)


def item(origin: int, x: int, old: int) -> Ballot:
    """Use a single-position transfer or an unmarked vote."""
    raw = (old, 0, 0, 0, 0, 0)
    pair = Pair(3, origin, max(0, x), 3, 1, 1, int(x >= 0), int(x >= 0), 0, 0)
    return Ballot(pair, raw, (-x - 1, *raw[1:]) if x >= 0 else raw, ambiguous=False)


def winner(members: list[Ballot], prompt: Words, method: str) -> Words:
    """Read the encoded result of one whole vote."""
    candidates = [option(b, prompt, method) for b in members]
    return choose(candidates, method, columns=False)[0]


class Grouping(unittest.TestCase):
    """Distinguish agreement by address, word, movement and offset."""

    def test_duplicate_words(self) -> None:
        """Identical words can have different origins at the same cut."""
        members = [item(12, -1, 13), item(33, 0, 16), item(44, 2, 17)]
        prompt = (22, 28, 22)
        self.assertEqual(winner(members, prompt, "position")[3], 13)
        self.assertEqual(winner(members, prompt, "mass")[3], 22)
        prompt = (22, 28, 23)
        self.assertEqual(winner(members, prompt, "mass")[3], 13)
        self.assertEqual(winner(members, prompt, "offset")[3], 22)
        self.assertTrue(winner(members, prompt, "offset")[2] & 64)

    def test_same_literal(self) -> None:
        """An unmarked winner can also be supported by a marked proposal."""
        members = [item(12, -1, 9), item(29, -1, 22), item(36, 1, 17)]
        prompt = (12, 22)
        self.assertEqual(winner(members, prompt, "mass")[3], 9)
        chosen = winner(members, prompt, "written")
        self.assertEqual(chosen[3], 22)
        self.assertEqual(chosen[2] & 3, 2)

    def test_mark_identity(self) -> None:
        """Allow unchanged X to support a transfer at the same position."""
        direct = item(18, 0, 22)
        same = direct._replace(key=direct.plain, pair=direct.pair._replace(flags=4))
        members = [item(7, -1, 11), same, item(20, 0, 19)]
        self.assertEqual(winner(members, (22,), "position")[3], 11)
        self.assertEqual(winner(members, (22,), "identity")[3], 22)

    def test_changes(self) -> None:
        """Take the first disagreement per page before filtering on available length."""
        a = (1, 2, 3, 4, 5, 6)
        b = (1, 2, 3, 4, 5, 7)
        panel = Paired()
        panel.add(Reference(0, (0,), clear=True, new=False), a, b)
        panel.add(Reference(0, b, clear=True, new=True), a, b)
        panel.add(Reference(1, b, clear=False, new=False), b, a)
        self.assertEqual(panel.counts(), (0, 0, 0, 2, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1))


class Fixture(unittest.TestCase):
    """Create a checkable binary ledger by hand, then corrupt individual fields."""

    root: Path = Path()
    folder: Path = Path()

    @override
    def setUp(self) -> None:
        """Place the earlier word before a 64-position block boundary."""
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        index = self.root / "links" / "index"
        prose = self.root / "prose"
        self.folder = prose / "returns"
        for place in (
            index,
            prose / "train",
            prose / "dev",
            prose / "literal",
            self.folder,
        ):
            place.mkdir(parents=True)
        names = ["", "iris", "by", "the", "hedge", "saw", "today"]
        rows = [[3] * 60, [1, 2, 3, 4, 5, 1, 6], [1] + [3] * 9300]
        text = [0, 0]
        starts = [2]
        for row in rows:
            text.extend(row)
            text.append(0)
            starts.append(len(text))
        (index.parent / "train.txt").write_text(
            "".join(" ".join(names[k] for k in row) + "\n" for row in rows),
            encoding="utf-8",
        )
        (index / "words").write_text("\n".join(names) + "\n", encoding="utf-8")
        numbers(index / "starts", starts)
        numbers(index / "text", text)
        counts = [0, 0]
        for j in range(1, len(names)):
            counts.append(counts[-1] + text.count(j))
        numbers(index / "counts", counts)
        (prose / "train" / "letters").write_bytes(bytes([0] + [1] * 6))
        numbers(prose / "train" / "pages", [0, 1, 2])
        masks = [0] * ((len(text) + 63) // 64)
        masks[1] = 1 << 4
        numbers(self.folder / "bits", masks, "Q")
        numbers(self.folder / "offset", [0, 0] + [1] * (len(masks) - 1))
        numbers(self.folder / "earlier", [63])
        (index.parent / "dev.txt").write_text("Rose by the hedge\n", encoding="utf-8")
        target = prose / "dev"
        (target / "new").write_text("rose\n", encoding="utf-8")
        (target / "letters").write_bytes(bytes([0] + [1] * 7))
        numbers(target / "starts", [2, 7])
        numbers(target / "text", [0, 0, 7, 2, 3, 4, 0])
        numbers(prose / "literal" / "dev.one", [0] * 24 + [3, 1, 1, 66, 1, 66, 1, 0])
        numbers(prose / "literal" / "dev.one.witnesses", [66])
        a = (3, 66, 0, 63, 0, 0, 1, 1, 1, 3)
        (self.folder / "dev.one.pairs").write_bytes(PAIR.pack(*a))
        reply = (5, 7, 6, 0, 0, 0)
        record = DECISION.pack(*a, 1, 1, 1, *reply, 5, 1, 6, 0, 0, 0, *reply)
        for rule in RULES:
            (self.folder / f"dev.one.{rule}").write_bytes(record)

    def test_occurrences(self) -> None:
        """Two records in different paragraphs cannot form an earlier link."""
        self.assertEqual(train(self.root).links, 1)
        numbers(self.folder / "earlier", [5])
        with self.assertRaisesRegex(ValueError, "earlier occurrence"):
            train(self.root)

    def test_corrupt_ballot(self) -> None:
        """Reject damaged winner records even if the answer remains unchanged."""
        request_check(self.root, "dev")
        text = Text(self.root, "dev")
        self.assertEqual(audit(text, Tables(self.root, "dev", "one"), 1, 1).outcomes, 7)
        path = self.folder / "dev.one.columns"
        record = bytearray(path.read_bytes())
        record[36] = 5
        path.write_bytes(record)
        with self.assertRaisesRegex(ValueError, "Vote mismatch"):
            audit(text, Tables(self.root, "dev", "one"), 1, 1)

    def test_missing_offer(self) -> None:
        """Detect silently omitted returns before considering the ballots."""
        (self.folder / "dev.one.pairs").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Pair disagreement"):
            audit(Text(self.root, "dev"), Tables(self.root, "dev", "one"), 1, 1)

    def test_grouped(self) -> None:
        """Verify both C++ ballot paths against the direct Python implementation."""
        exe = self.root / "group"
        path = self.root / "output"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                Path(__file__).with_name("group.cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, self.root, "dev", path], check=True, capture_output=True)
        data = mapped(path)
        self.assertEqual(
            audit(
                Text(self.root, "dev"), Tables(self.root, "dev", "one"), 1, 1, data
            ).pairs,
            1,
        )
