# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Test resuming an exact prefix without a reference correction."""

from __future__ import annotations

import unittest

from ai.training.editions.write.checks.restart import END, Reply, attempt, classify

ROW = ("start", "a", "b", "c", "d", "e", "f", END)


def entry(q: int, x: int, output: tuple[str, ...], first: int = 1) -> Reply:
    """Construct one local path with a configurable first proposal width."""
    rest = [f"{x + i},{q + i},0,1,1,0,2,2,1" for i in range(first, len(output))]
    top = f"{x},{q},0,{first},{first},0,2,2,1"
    return Reply(
        output,
        x,
        q,
        0,
        first,
        first,
        top,
        rest[0] if rest else "",
        " ".join([top, *rest]),
    )


def usual() -> dict[int, Reply]:
    """Assume every supplied opening would lead to the true suffix."""
    return {i: entry(i, i, ROW[i:]) for i in range(1, len(ROW))}


class Restart(unittest.TestCase):
    """Supply deliberately disagreeing paths."""

    def test_no_correction(self) -> None:
        """Never require an adjacent record once the generated word is wrong."""
        path = {1: entry(1, 1, ("wrong",))}
        r = attempt(path, ROW, 1, whole=False, budget=42)
        self.assertFalse(any(r))

    def test_backward(self) -> None:
        """A new alignment can recover a previously skipped position."""
        path = usual()
        path[1] = entry(1, 4, ("a", "wrong"))
        self.assertEqual(classify(path[1], path[2]), "boundary_back")
        r = attempt(path, ROW, 1, whole=False, budget=42)
        self.assertFalse(r.normal)
        self.assertTrue(all(r[1:]))

    def test_forward(self) -> None:
        """Moving forward can skip a needed position."""
        path = usual()
        path[2] = entry(2, 8, ("wrong",))
        self.assertEqual(classify(path[1], path[2]), "boundary_ahead")
        r = attempt(path, ROW, 1, whole=False, budget=42)
        self.assertTrue(r.normal and r.back and r.recover)
        self.assertFalse(r.once or r.each or r.units)

    def test_unit(self) -> None:
        """Write the whole proposal before reconsidering any new origin."""
        path = usual()
        path[1] = entry(1, 1, ROW[1:], first=2)
        path[2] = entry(2, 0, ("wrong",))
        self.assertEqual(classify(path[1], path[2]), "inside_back")
        r = attempt(path, ROW, 1, whole=False, budget=42)
        self.assertTrue(r.normal and r.units and r.back and r.recover)
        self.assertFalse(r.once or r.each)

    def test_later_return(self) -> None:
        """A decision at a later boundary can still move back."""
        path = usual()
        path[1] = entry(1, 4, ("a", "b", "wrong"))
        path[2] = entry(2, 5, ("b", "wrong"))
        r = attempt(path, ROW, 1, whole=False, budget=42)
        self.assertFalse(r.normal or r.once or r.back)
        self.assertTrue(r.recover)

    def test_whole(self) -> None:
        """Every generation to End must supply the terminal symbol."""
        path = usual()
        path[7] = entry(7, 8, ("more",))
        r = attempt(path, ROW, 1, whole=True, budget=42)
        self.assertTrue(r.normal)
        self.assertFalse(r.each or r.units)
        self.assertIsNone(r.once)

    def test_same_origin(self) -> None:
        """Reject a changed forecast at an identical completed boundary."""
        path = usual()
        self.assertEqual(classify(path[1], path[2]), "boundary_same")
        with self.assertRaisesRegex(ValueError, "Same boundary"):
            classify(path[1], entry(2, 2, ("wrong",)))
