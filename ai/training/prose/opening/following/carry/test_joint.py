# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise the whole transfer, restart and same-supporter alternatives."""

from __future__ import annotations

import unittest

from ai.training.prose.opening import test_opening as opening
from ai.training.prose.opening.following import replay
from ai.training.prose.opening.following import run as first
from ai.training.prose.opening.following.carry import write
from ai.training.prose.opening.following.records import generated


class JointTest(unittest.TestCase):
    """Every training opening returns twice but no author continuation is supplied."""

    def test_returns(self) -> None:
        """Generate two distinct returns from prompts of different widths."""
        opening.Suite.setUpClass()
        self.addCleanup(opening.Suite.doClassCleanups)
        fixture = opening.Suite()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        rows = [
            f"{y} alpha beta gamma delta epsilon first {y} second third fourth fifth sixth seventh eighth {y} ninth tenth"
            for y in ("Red", "Blue Hill", "East Green Park")
        ]
        prompts = [
            f"{x} alpha beta gamma delta epsilon"
            for x in ("Rose", "Deep Lake", "Golden City Road")
        ]
        data = fixture.prepare(rows, [0, 1, 2], prompts)
        fixture.verify(data)
        first.generate(fixture.root, fixture.out, "dev")
        replay.run(fixture.root, fixture.out, "dev")
        write.run(fixture.root, fixture.out, "dev")
        folder = fixture.out / "following" / "dev"
        blocks = list(generated(folder, "beyond"))
        fresh = list(write.read(folder / "carry.records"))
        self.assertEqual(len(blocks), len(prompts))
        for width, (a, b) in enumerate(zip(blocks, fresh, strict=True), 1):
            y = tuple(data.dev.row(a.d.row)[:width])
            row = data.rows[0]
            expected = (*row[6:7], *y, *row[8:15], *y, *row[16:18])
            self.assertEqual(a.block, expected[:6])
            self.assertEqual(b.replies["carry"], expected[6:12])
            self.assertNotEqual(a.replies["pool"], expected[6:12])
            self.assertEqual(b.result.votes, 3)
            self.assertEqual(b.result.h, width + 2)
            if width < 3:
                self.assertTrue(a.active)
                self.assertEqual(a.replies["again"], expected[6:12])
            else:
                # The fresh three-position ending includes the unknown "Road".
                # Only the original supporters can still supply "Golden".
                self.assertFalse(a.active)
                self.assertEqual(a.replies["again"], a.replies["one"])
                self.assertEqual(a.replies["again"], (*expected[6:11], row[0]))
