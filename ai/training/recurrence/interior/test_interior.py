"""Test all continuations against explicit overlays of small training intervals."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from itertools import product, starmap
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.recurrence.interior.audit import (
    Donor,
    compare,
    expected,
    overlap,
    select,
    vote,
)
from ai.training.recurrence.interior.origins import project
from ai.training.recurrence.interior.report import Counts, Outcome
from ai.training.recurrence.interior.request import Request, useful
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq

B = (10, 11)
C = (12, 13, 14)
type Row = tuple[Seq, Seq, Seq]


def encode(i: int, bits: Seq) -> Row:
    """Construct names of unequal widths and several kinds of ending."""
    x = (50 + i,) if i % 2 else (50 + i, 24)
    p = (*B, 20, *bits, 21, *C)
    if i % 7 < 3:
        return x, p, (*x, 2 + i % 2, 18)
    if i % 7 == 3:
        return x, p, (22,) * 5 + x
    if i % 7 == 4:
        return x, p, ()
    return x, p, (23, 2 + i % 3, 12, 13, 3, 24)


def table(folder: Path, rows: list[Row]) -> list[tuple[Donor, int]]:
    """Prepare one original B,C training pool with every kind of vote."""
    text = array("I", [0, 0])
    starts = array("I")
    sites = array("I")
    out: list[tuple[Donor, int]] = []
    for i, (x, p, reply) in enumerate(rows):
        starts.append(len(text))
        text.extend(x + p + reply + (0,))
        h = next((j for j in range(6) if reply[j : j + len(x)] == x), 6)
        sites.extend((i, len(x) + len(p), len(x), h))
        out.append((Donor(i, p, (*reply, 0)), h))
    starts.append(len(text))
    groups = f"10 11 12 13 14 0 {len(rows)} {sum(h < 6 for _, h in out)}\n"
    (folder / "frames").write_text(groups, encoding="ascii")
    (folder / "text").write_bytes(text)
    (folder / "sites").write_bytes(sites)
    (folder / "starts").write_bytes(starts)
    # Only the shape of these two arrays is required by the corpus constructor.
    (folder / "counts").write_bytes(array("I", [0] * (max(text) + 2)))
    (folder / "characters").write_bytes(bytes(max(text) + 1))
    return out


def offers(
    rows: list[Row], items: list[tuple[Donor, int]], *, post: bool
) -> list[Donor]:
    """Mark each occurrence of the opening, substituting two positions."""
    out = []
    for entry, h in items:
        w = len(rows[entry.site][0])
        if post and h:
            continue
        if post:
            reply = entry.answer[w:]
        elif h == 6:
            reply = entry.answer
        else:
            reply = (*entry.answer[:h], -1, -2, *entry.answer[h + w :])
        out.append(Donor(entry.site, entry.p, reply[:6]))
    return out


def prompts() -> Iterator[tuple[Seq, int]]:
    """Include larger literal suffixes, empty intervals and overlapping edges."""
    for n in range(5):
        for middle in product((1, 2), repeat=n):
            for suffix in (3, 4, 6):
                yield (251, 252, *B, 15, *middle, 16, *C), suffix
    yield (251, 252, *B, *C), 3
    yield (251, 252, *B, 20, 1, 2, 21, *C), 3
    yield (251, 252, *B, 20, 1, 2, 2, 2, 1, 21, *C), 4


def prepare(path: Path, items: list[Donor], *, post: bool) -> list[dict[str, Seq]]:
    """Make predictions with the slow procedure first."""
    results = []
    with path.open("w", encoding="ascii") as f:
        for i, (p, suffix) in enumerate(prompts()):
            q = Request(
                i, i, len(p), 0, 2, 2, 3, 0 if post else suffix, len(items), 0, 0, 0, p
            )
            if post:
                q = q._replace(first=vote(items).first)
            else:
                chosen, n, _, _ = select(q, items)
                q = q._replace(matched=n, sites=len(chosen), first=vote(chosen).first)
            print(q.line(), file=f)
            results.append(expected(q, items))
    return results


class Tests(unittest.TestCase):
    """Check direction, genuine omission and a complete execution."""

    def test_same_masses(self) -> None:
        """Use an example where the two ends give no contiguous extensions."""
        p = (7, 1, 2, 3, 8)
        a = (9, 3, 2, 1, 4)
        b = (9, 1, 2, 3, 4)
        self.assertEqual(overlap(p, a), overlap(p, b))
        self.assertEqual(compare(p, a), (1, 1, 1))
        self.assertEqual(compare(p, b), (3, 3, 3))
        self.assertEqual(compare(p, a[::-1]), (3, 3, 3))

    def test_separate_addresses(self) -> None:
        """Allow repeated spellings, yet only one vote per position per origin."""
        self.assertEqual(overlap((1, 1, 1, 2), (1, 1, 3)), 2)
        self.assertEqual(compare((1, 1, 1, 2), (1, 1, 3)), (2, 2, 2))
        self.assertEqual(compare((1, 2, 3), (4, 1, 2, 3, 5)), (3, 0, 0))

    def test_independent_origins(self) -> None:
        """Require a non-edge displacement and distinguish a separated match."""
        x = (1, 2, 3, 4, 5, 6)
        letters = bytes([1]) * 20
        s = project(x, (4, 1, 9, 3, 8, 5), letters)
        self.assertEqual((s.anywhere, s.ends, s.offsets), (3, 0, {1: [0, 2, 4]}))
        self.assertTrue(s.separated)
        self.assertTrue(s.distinct)
        t = project(x, (2, 1, 2, 3, 7, 8), letters)
        self.assertFalse(t.separated)
        self.assertEqual(t.anywhere, 3)

    def test_eligibility(self) -> None:
        """Leave single witnesses and completely covered openings alone."""
        d = {"sites": "2", "cut": "9", "w": "2", "b": "3", "matched": "6"}
        self.assertTrue(useful(d, 3))
        self.assertFalse(useful(d, 4))
        self.assertFalse(useful({**d, "sites": "1"}, 3))
        self.assertFalse(useful({**d, "matched": "7"}, 3))

    def test_generated(self) -> None:
        """An earlier error prevents any gain on a later ballot."""
        target = (1, 2, 3, 4, 5, 6)
        c = Counts()
        c.add(
            Outcome(
                0, 6, target, reached=False, choices={"edge": target, "tie": target}
            )
        )
        self.assertEqual((c.six, c.reached, c.scores["tie"].six), (1, 0, 0))

    def test_executable(self) -> None:
        """Compare all 192 complete ballots including unavailable and tied evidence."""
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t)
            exe = compile_program("interior/inside", folder)
            all_bits = [b for n in range(4) for b in product((1, 2), repeat=n)]
            rows = list(starmap(encode, enumerate(all_bits)))
            raw = table(folder, rows)
            for post in (False, True):
                items = offers(rows, raw, post=post)
                file = folder / "questions"
                want = prepare(file, items, post=post)
                subprocess.run(
                    [exe, folder, folder, file], capture_output=True, check=True
                )
                answer = records(file.with_suffix(".votes"))
                for x, y in zip(want, answer, strict=True):
                    self.assertEqual(x, {k: numbers(v) for k, v in y.items()})
