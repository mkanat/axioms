# ruff: file-ignore[pytest-unittest-assertion]
"""Check the changed positions and the symmetry of their local neighborhoods."""

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.editions.write.repeat.roles.pivot.order.align import Match, choose
from ai.training.editions.write.repeat.roles.pivot.order.read import entries
from ai.training.editions.write.repeat.roles.pivot.order.requests import group
from ai.training.editions.write.repeat.roles.pivot.origins import Cut
from ai.training.editions.write.repeat.roles.pivot.test_pivot import specimen


class OrderChecks(unittest.TestCase):
    """Use synthetic requests and verify balanced masking without running a writer."""

    def test_exchange(self) -> None:
        """An exchange of two existing symbols keeps the whole inventory fixed."""
        a, b, c, d = group(specimen(), "long")
        for p, q in ((a, b), (c, d)):
            x, y = p.p.source, q.p.source
            self.assertEqual(Counter(x), Counter(y))
            self.assertNotEqual(x[p.first], y[p.first])
            self.assertEqual(x[p.first], y[p.last])
            self.assertEqual(x.index("you", 1) - p.last, 8)
        self.assertNotEqual(a.p.label, b.p.label)
        self.assertEqual(c.p.label, d.p.label)

    def test_origins(self) -> None:
        """Changing the first neighboring Mass breaks a two-sided match."""
        for kind, ok in (("short", True), ("long", True), ("other", False)):
            a = group(specimen(), kind)[0]
            t = next(a.p.cases(0)).q
            u = Cut("whether", t.x[a.first + 1], t.j - a.first, 1, 5)
            v = Cut("on", "the", t.j - a.last, 0, 5)
            z = Match.measure(t, u, v)
            self.assertGreater(z.left, 0)
            self.assertEqual(z.right > 0, ok)
            self.assertEqual(choose([z], "left"), v)
            self.assertEqual(choose([z], "both"), v if ok else None)
            self.assertEqual(choose([z], "former"), u if ok else None)

    def test_reader_order(self) -> None:
        """The saved inputs produce two judgments for every sampled modern request."""
        packets = entries()
        self.assertEqual(len(packets), 288)
        self.assertEqual(set(Counter(p.key for p in packets).values()), {2})
        self.assertEqual(len({p.key[:-2] for p in packets}), 24)
