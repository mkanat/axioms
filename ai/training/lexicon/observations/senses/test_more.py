# ruff: file-ignore[pytest-unittest-assertion]
"""Check exact rearrangements, held-out questions and alternative donor rules."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import factorial
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.lexicon.observations.senses.augment.prepare import choose
from ai.training.lexicon.observations.senses.augment.score import (
    REPLACEMENTS,
    average,
    leaders,
)
from ai.training.lexicon.observations.senses.complete import Offer
from ai.training.lexicon.observations.senses.engines import compile_program
from ai.training.lexicon.observations.senses.fresh import Reader, unseen
from ai.training.lexicon.observations.senses.oracle import exact
from ai.training.lexicon.observations.senses.screen import WORK
from ai.training.lexicon.observations.senses.test_senses import invented

type Rows = list[tuple[int, int]]
type Rank = tuple[int, ...]


def reference(rows: dict[int, Rows], phase: int) -> dict[str, list[list[int]]]:
    """Enumerate all candidates from x using independent Python counters."""
    direct = rows[1]
    profiles = rows
    if phase:
        direct = direct[:6] if phase == 1 else direct[6:]
        profiles = {i: (v[6:] if phase == 1 else v[:6]) for i, v in rows.items()}
    d = Counter(w for _, w in direct if w)
    j = Counter(w for previous, w in direct if previous == 12 and w)
    candidates: dict[str, dict[int, Rank]] = {}
    for c in d:
        seen = {i for i, data in profiles.items() if i != 1 and (12, c) in data}
        a = len(seen)
        p = sum(any(w == c for _, w in profiles[y]) for y in [2, 3])
        r = sum(
            any(
                previous == 12 and data[(k + 1) % len(data)][1] == c
                for k, (previous, _) in enumerate(data)
            )
            for data in [profiles[2], profiles[3]]
        )
        w = len(seen & {2, 3})
        item: dict[str, Rank] = {
            "direct": (d[c],),
            "literal": (j[c], d[c]),
            "partner": (j[c], w, d[c]),
            "last_partner": (j[c], d[c], w),
            "marginal": (j[c], p, d[c]),
            "rotated": (j[c], r, d[c]),
            "any": (j[c], a, d[c]),
            "product": (j[c], d[c] * w, d[c]),
            "product_any": (j[c], d[c] * a, d[c]),
            "hold": (j[c], d[c], a, p),
            "hold_partner": (j[c], d[c], a, p, w),
        }
        for i in range(5):
            item[f"replace{i}"] = (j[c], len(seen & {4, 5}), d[c])
        for rule, key in item.items():
            candidates.setdefault(rule, {})[c] = key
    top: dict[str, list[list[int]]] = {}
    for name, values in candidates.items():
        top[name] = []
        for key in sorted(set(values.values()), reverse=True):
            top[name].append(sorted(c for c in d if values[c] == key))
            if sum(map(len, top[name])) >= 5:
                break
    return top


class More(unittest.TestCase):
    """Keep independent calculations small enough to inspect directly."""

    def test_credit(self) -> None:
        """Split all tied places even when many endings have one observation."""
        offer = Offer(16, 8, {1: 5, 2: 5, **dict.fromkeys(range(3, 9), 1)})
        offer.check()
        self.assertEqual(offer.credit(1, 1), Fraction(1, 2))
        self.assertEqual(offer.credit(2, 5), 1)
        self.assertEqual(offer.credit(4, 5), Fraction(1, 2))
        self.assertEqual(sum(offer.credit(i, 5) for i in range(1, 9)), 5)
        self.assertEqual(offer.credit(10, 5), 0)

    def test_order(self) -> None:
        """Compare exact means to literal enumeration, including repeated words."""
        context = (1, 2, 2, 3, 4)
        slots = (2, 4, 5, 6, 7)
        mask = sum(1 << i for i in slots)
        rows = [
            (0, 0, 1, 2, 3, 2, 2, 4, 1, 0, 0, 0),
            (0, 0, 3, 1, 2, 3, 1, 2, 2, 2, 0, 0),
            (0, 1, 3, 4, 4, 2, 2, 2, 1, 0, 0, 0),
        ]
        expanded = [dict(zip(slots, context, strict=True)).get(i, 0) for i in range(12)]
        WORK.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK) as tmp:
            p = Path(tmp)
            (p / "positions.bin").write_bytes(
                array("I", [w for r in rows for w in r]).tobytes()
            )
            (p / "records.bin").write_bytes(array("Q", [0, 0, 3, 3, 3, 3]).tobytes())
            (p / "questions.tsv").write_text(
                " ".join(map(str, [0, 1, mask, *expanded])) + "\n"
            )
            subprocess.run(
                [compile_program("arrange", p), p, p], check=True, capture_output=True
            )
            out = list(map(int, (p / "answers.tsv").read_text().split()))[3:]
        for i, mode in enumerate(("observed", "all", "side", "distance")):
            values = []
            for choices in permutations(slots):
                if mode == "observed" and choices != slots:
                    continue
                if mode == "side" and any(
                    (a < 6) != (b < 6) for a, b in zip(choices, slots, strict=True)
                ):
                    continue
                if mode == "distance" and any(
                    a not in {b, 11 - b} for a, b in zip(choices, slots, strict=True)
                ):
                    continue
                values.append(
                    exact(dict(sorted(zip(choices, context, strict=True))), rows)
                )
            for k in [0, 1]:
                wanted = Fraction(sum(v[k] for v in values), len(values))
                self.assertEqual(Fraction(out[3 * i + k + 1], factorial(12)), wanted)

    def test_augmentation(self) -> None:
        """Compare all leading tie groups across common and disjoint book splits."""
        data: dict[int, Rows] = {
            1: [
                (12, 1),
                (12, 5),
                (11, 1),
                (9, 3),
                (12, 8),
                (4, 4),
                (12, 2),
                (12, 3),
                (12, 7),
                (4, 5),
                (7, 2),
                (4, 6),
            ],
            2: [
                (12, 3),
                (12, 7),
                (12, 7),
                (10, 2),
                (0, 2),
                (12, 0),
                (4, 1),
                (12, 5),
                (12, 8),
                (12, 2),
            ],
            3: [
                (12, 2),
                (11, 1),
                (4, 4),
                (12, 6),
                (12, 7),
                (3, 4),
                (12, 8),
                (0, 4),
                (0, 2),
            ],
            4: [(12, 1), (11, 3), (12, 6), (12, 1), (12, 3), (11, 2), (12, 6), (12, 5)],
            5: [
                (12, 1),
                (12, 4),
                (12, 5),
                (12, 8),
                (12, 6),
                (0, 1),
                (12, 1),
                (12, 3),
                (12, 4),
            ],
            6: [(12, 8), (12, 7), (12, 6), (12, 1), (12, 0), (11, 1), (12, 3), (12, 2)],
        }
        WORK.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK) as tmp:
            p = Path(tmp)
            (p / "alpha.bin").write_bytes(bytes([0] + [1] * 12))
            (p / "profiles.tsv").write_text(
                "".join(f"{i} {len(row)} 6\n" for i, row in data.items())
            )
            (p / "neighbors.bin").write_bytes(
                array(
                    "I", [w for rows in data.values() for row in rows for w in row]
                ).tobytes()
            )
            (p / "prompts.tsv").write_text("1 12 1 2 2 3" + " 4 5" * 5 + "\n")
            tool = compile_program("offer", p)
            for phase in range(3):
                subprocess.run(
                    [tool, p, p, str(phase)], check=True, capture_output=True
                )
                given = {}
                for row in (p / f"answers{phase}.tsv").read_text().splitlines():
                    _, name, *groups = row.split()
                    given[name] = [list(map(int, x.split(","))) for x in groups]
                self.assertEqual(given, reference(data, phase))


class Acquisition(unittest.TestCase):
    """Check the hold-out screens, common sample cutoff and offer weights."""

    def test_segments(self) -> None:
        """Exclude overlaps irrespective of punctuation or extra words."""
        old: set[tuple[str, ...]] = {
            ("i", "look", "at", "the", "old", "book"),
            ("the", "old", "blue", "book"),
        }
        self.assertFalse(unseen(invented("I look, at the old book on track.", 0), old))
        self.assertTrue(unseen(invented("I look at the old track.", 0), old))
        self.assertFalse(
            unseen(
                invented("The old blue track.", 0), {("the", "old", "blue", "track")}
            )
        )

    def test_prompt(self) -> None:
        """Keep marked sites separate from novel surrounding positions."""
        a = invented("You saw the track again soon.", 0)
        b = invented("You saw the track yesterday.", 1)
        probe = Reader(set(), set(), {}, set(), {"you", "saw", "track", "again"})
        first = probe.site(a)
        second = probe.site(b)
        if first is None or second is None:
            self.fail("Missing highlighted site")
        self.assertEqual(first.panel, "head")
        self.assertEqual(len(list(choose({1: first, 2: second}))), 1)
        alternative = probe._replace(open_heads={"saw", "the"}).site(a)
        if alternative is None:
            self.fail("Missing separate site")
        self.assertEqual(alternative.panel, "other")
        self.assertEqual(alternative.index, 1)

    def test_weights(self) -> None:
        """Distinguish a change in order from an actual loss of top-k credit."""
        choices = leaders([[4, 5], [1], [2, 3, 6, 7]], 5)
        self.assertEqual(
            choices,
            {
                4: 1,
                5: 1,
                1: 1,
                2: Fraction(1, 2),
                3: Fraction(1, 2),
                6: Fraction(1, 2),
                7: Fraction(1, 2),
            },
        )
        self.assertEqual(choices, leaders([[1], [4, 5], [2, 3, 6, 7]], 5))
        self.assertEqual(sum(average(dict.fromkeys(REPLACEMENTS, choices)).values()), 5)

    def test_profiles(self) -> None:
        """Locate a book split even if an earlier excluded work contains the same Mass."""
        WORK.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=WORK) as tmp:
            p = Path(tmp)
            (p / "books.tsv").write_text("a 1 3 0\nb 1 2 1\nc 1 3 1\n")
            (p / "input").write_bytes(
                array("I", [0, 0, 1, 1, 1, 0, 1, 2, 0, 2, 1, 2, 0]).tobytes()
            )
            (p / "exposure.bin").write_bytes(array("I", [0, 2, 3]).tobytes())
            (p / "records.bin").write_bytes(array("Q", [0, 0, 2, 5]).tobytes())
            (p / "origins.txt").write_text("1\n2\n9\n")
            positions = [(0, 2), (2, 2), (1, 0), (0, 1), (1, 0)]
            rows = [
                n for a, b in positions for n in (0, 0, 0, 0, 0, a, b, 0, 0, 0, 0, 0)
            ]
            (p / "positions.bin").write_bytes(array("I", rows).tobytes())
            tool = compile_program("profiles", p)
            subprocess.run([tool, p / "input", p, p], check=True, capture_output=True)
            self.assertEqual(
                (p / "profiles.tsv").read_text(), "1\t2\t1\n2\t3\t1\n9\t0\t0\n"
            )
            self.assertEqual(
                (p / "neighbors.bin").read_bytes(),
                array("I", [n for row in positions for n in row]).tobytes(),
            )
