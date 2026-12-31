# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check chaining, movement, state recurrence and writing on an isolated training table."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from struct import Struct

from ai.training.completion.index import build
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.reopen.assess import loop, repeating, state
from ai.training.recurrence.reopen.chain import (
    OUT,
    SIZES,
    Choice,
    Entry,
    matched,
    visit,
)
from ai.training.recurrence.reopen.exchange import Donors
from ai.training.recurrence.reopen.prior import contained, pieces
from ai.training.recurrence.reopen.report import add, pool, returns
from ai.training.recurrence.reopen.verify import Decision, Trail, trails
from ai.training.recurrence.survey import compile_program, prepare


class Chain(unittest.TestCase):
    """Small hand-checked histories expose errors in lookahead or termination."""

    def test_visit(self) -> None:
        """Step is gated by the six-place vote, and commits only one position."""
        f = {"whole": "3 4 0", "column": "2 1 0"}
        m = {
            "move_vote": "2 1 8 3",
            "move": "1 2 3 9 0",
            "step_vote": "1 0 6 6",
            "step": "7 8 0",
        }
        n = {"raw": "5 0", "move": "9 0", "step": "0"}
        self.assertEqual(
            visit(f, m, n),
            Choice(((3, 4, 0), (1, 2, 3, 9, 0), (2,), (7,), (5, 0), (9, 0)), (3, 6, 0)),
        )
        m["move_vote"] = "1 0 8 3"
        self.assertEqual(visit(f, m, n).blocks[:4], visit(f, None, None).blocks[:4])

    def test_chaining(self) -> None:
        """Reopen after a correct block, stop at a partial error, early End or abstention."""
        line = (*range(1, 17), 0)
        calls = [
            Choice(tuple(line[q : q + d] for d in SIZES), (6, 6, 6))
            for q in range(1, len(line))
        ]
        calls[6] = Choice(
            (
                (8, 9, 0),
                (8, 9, 10, 11, 12, 13),
                (),
                (0,),
                (99, 8, 9, 10, 11, 12),
                (8, 9, 10, 11, 12, 13),
            ),
            (6, 6, 6),
        )
        scores = [x for _, x in matched(line, calls)]
        self.assertEqual(scores[0], (8, 16, 6, 6, 6, 16))
        self.assertEqual(scores[1], (15, 15, 5, 5, 15, 15))
        self.assertEqual(scores[-1], (1,) * 6)

    def test_reached(self) -> None:
        """A return after a mistake at an earlier token is outside the exact path."""
        page = [Entry(0, q, 12 - q, (6, 6, 6), (0,) * 6) for q in range(1, 13)]
        page[0] = Entry(0, 1, 11, (6, 6, 6), (7, 12, 0, 0, 7, 6))
        page[6] = Entry(0, 7, 5, (1, 0, 1), (1, 6, 0, 0, 1, 0))
        slots = returns(page)[0]
        self.assertEqual(slots[0], 7)
        self.assertGreater(slots[2], 11)
        tally: Counter[str] = Counter()
        add(tally, page, page[0], 10, slots)
        self.assertEqual(tally["WholePreferafter_gain"], 1)
        self.assertEqual(tally["WholePreferat_x_gain"], 1)
        all_pages: Counter[str] = Counter()
        pool(all_pages, tally)
        self.assertEqual(all_pages["WholePreferplus"], 1)

    def test_state(self) -> None:
        """Check the exact ordered suffix, short prefixes and both longer flanks."""
        d = Decision(tuple(range(1, 41)), 16, 6, (1,))
        interior = d._replace(visible=(*d.visible[:20], 50, *d.visible[21:]))
        self.assertEqual(state(3, d), state(3, interior))
        for pos in (0, 16, 25, 39):
            altered = d._replace(visible=(*d.visible[:pos], 50, *d.visible[pos + 1 :]))
            self.assertNotEqual(state(3, d), state(3, altered))
        self.assertEqual(
            state(1, d._replace(visible=d.visible[:20])), (d.visible[:20],)
        )

    def test_loop(self) -> None:
        """A repeated state can certify a cycle even before three copies."""
        p = (1, 2) * 15
        steps = []
        for x in (1, 2) * 18:
            steps.append(Decision(p, 2, 6, (x,)))
            p += (x,)
        self.assertEqual(loop(Trail(0, 3, steps)), (0, 2))
        self.assertTrue(repeating((1, 2) * 18))
        self.assertFalse(repeating((1, 2) * 17 + (2, 1)))
        with self.assertRaises(ValueError):
            loop(Trail(0, 5, steps))

    def test_prior(self) -> None:
        """Two seen six-token replies need not be seen together."""
        words = tuple(range(1, 13))
        text = (*words[:6], 77, *words[6:])
        self.assertTrue(all(contained(text, q) for q in pieces(words)))
        self.assertFalse(contained(text, words))

    def test_write(self) -> None:
        """Moving an unseen name works in a block but its first word alone has no suffix."""
        OUT.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            root = Path(tmp)
            index = root / "index"
            words = root / "train"
            middle = "is a small rural town"
            ending = "may return at dawn ."
            names = ("Alpha", "Beta", "Gamma")
            words.write_text(
                "".join(f"{x} {middle} {x} {ending}\n" for x in names), encoding="utf-8"
            )
            with redirect_stdout(io.StringIO()):
                build(words, index)
            prepare(index, root)
            v = Vocab(index)
            (root / "frames").write_text(
                " ".join(map(str, v.encode(middle))) + " 0 3 3\n", encoding="ascii"
            )
            site = Struct("=4I")
            (root / "sites").write_bytes(
                b"".join(site.pack(i, 6, 1, 0) for i in range(3))
            )
            donor = Donors(index, root)
            left = tuple(v.encode(middle))
            right = tuple(v.encode(ending))
            self.assertTrue(donor.contains(0, 0, left, right))
            self.assertFalse(donor.contains(0, 0, left[::-1], right))
            self.assertFalse(donor.contains(0, 0, left, (*right, 1)))
            with self.assertRaises(ValueError):
                donor.contains(0, 1, left, right)
            prompt = v.encode("Emerald City " + middle)
            (root / "demo.extra").write_bytes(bytes([1, 1]))
            (root / "demo.prompts").write_text(
                " ".join(map(str, [0, len(prompt), *prompt])) + "\n", encoding="ascii"
            )
            subprocess.run(
                [compile_program("reopen/roll", root), index, root, root / "demo"],
                check=True,
            )
            result = [t.written for t in trails(f"{root.name}/demo")]
            old = (*v.encode("Alpha " + ending), 0)
            new = (*v.encode("Emerald City " + ending), 0)
            self.assertEqual(result, [old, new, old[:1], new[:1], old, new])
