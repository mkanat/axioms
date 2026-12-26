"""Exercise the independent verifier and the prepared table of §§9 and 10.

Line supplies the solver instructions and a reference drawing. Here each role
is assigned to an actual individual, which can belong to the protected input.
Doubled integer coordinates allow half-integral final midpoints.
"""

from __future__ import annotations

from itertools import combinations
from math import gcd
from typing import TYPE_CHECKING, override

if TYPE_CHECKING:
    from complexity.gcd.check_construction import Point

if TYPE_CHECKING or __package__:
    from complexity.gcd.check_construction import Line
else:
    from check_construction import Line

type Position = tuple[int, int]


class Verifier(Line):
    """Run the original solver with protected bystanders and reusable helpers."""

    def __init__(self, a: int, b: int, extra: dict[Point, Position]) -> None:
        """Protect every supplied point before the first solver placement."""
        anchors = {"A": (0, 0), "X": (a, 0), "B": (a + b, 0)}
        self.given = {p: (2 * x, 2 * y) for p, (x, y) in (anchors | extra).items()}
        if len(set(self.given.values())) != len(self.given):
            raise ValueError("Two individuals cannot share a position")
        self.drawing = self.given.copy()
        self.roles = {p: p for p in anchors}
        self.tests = 0
        self.writes = 0
        super().__init__(a, b)

    def squared(self, p: Point, q: Point) -> int:
        """Evaluate a squared length inside a question or the external check."""
        x, y = self.drawing[p]
        u, v = self.drawing[q]
        return (x - u) ** 2 + (y - v) ** 2

    def middle(self, p: Point, h: Point, q: Point) -> bool:
        """Ask the two midpoint questions."""
        self.tests += 2
        ph = self.squared(p, h)
        equal = ph == self.squared(h, q)
        half = 4 * ph == self.squared(p, q)
        return equal and half

    def obtain(self, p: Point, q: Point, *, reflect: bool, reuse: bool) -> Point:
        """Find a midpoint or reflection, making it only if the place is vacant."""
        for h in self.drawing:
            if h in {p, q}:
                continue
            middle, last = (q, h) if reflect else (h, q)
            if self.middle(p, middle, last):
                return h
        dest = f"helper{len(self.drawing)}"
        if reuse:
            for h in self.drawing:
                if h not in self.given and h not in self.roles.values():
                    dest = h
                    break
        x, y = self.drawing[p]
        u, v = self.drawing[q]
        if reflect:
            position = (2 * u - x, 2 * v - y)
        else:
            if (x + u) % 2 or (y + v) % 2:
                raise AssertionError("Nonintegral test coordinate")
            position = ((x + u) // 2, (y + v) // 2)
        if position in self.drawing.values():
            raise AssertionError("Missed occupant")
        self.drawing[dest] = position
        self.writes += 1
        return dest

    def assign(self, dest: Point, a: Point, b: Point, *, reflect: bool) -> None:
        """Release one role and compare its reassignment with the reference run."""
        self.roles.pop(dest, None)
        h = self.obtain(self.roles[a], self.roles[b], reflect=reflect, reuse=True)
        if h in self.roles.values() or self.drawing[h] != (2 * self.pos[dest], 0):
            raise AssertionError(self.roles)
        self.roles[dest] = h
        if len(self.drawing) > len(self.given) + 6:
            raise AssertionError("Solver exceeded six helpers")

    @override
    def extend(self, dest: Point, a: Point, b: Point) -> None:
        """Follow a reflection instruction."""
        super().extend(dest, a, b)
        self.assign(dest, a, b, reflect=True)

    @override
    def halve(self, dest: Point, a: Point, b: Point) -> None:
        """Follow a bisection instruction."""
        super().halve(dest, a, b)
        self.assign(dest, a, b, reflect=False)

    def compare(self, p: Point, q: Point, u: Point, v: Point) -> bool:
        """Compare two pairs by role assignments, midpoint tests and a tie."""
        if {p, q} == {u, v}:
            return True
        if {p, q} & {u, v}:
            self.tests += 1
            return self.squared(p, q) == self.squared(u, v)
        # Keep each midpoint occupied until the other two roles are assigned.
        h = self.roles["midH"] = self.obtain(p, u, reflect=False, reuse=True)
        j = self.roles["midJ"] = self.obtain(q, u, reflect=False, reuse=True)
        k = self.obtain(p, v, reflect=False, reuse=True)
        del self.roles["midH"], self.roles["midJ"]
        if j == k:
            return True
        self.tests += 1
        return self.squared(h, j) == self.squared(h, k)

    def check_table(self) -> None:
        """Compute once, store the comparisons, then read each stored sign."""
        first, last = self.run()
        p, q = self.roles[first], self.roles[last]
        verdicts = {
            pair: self.compare(p, q, *pair) for pair in combinations(self.given, 2)
        }
        m = len(self.given)
        if len(self.drawing) > m + 9:
            raise AssertionError("Midpoints exceeded the stock bound")
        self.roles.clear()
        spare = [h for h in self.drawing if h not in self.given]
        # Exhibit vacant positions realizing the required preferences.
        top = max(y for _, y in self.drawing.values())
        table = {}
        for index, (pair, correct) in enumerate(verdicts.items(), start=1):
            h = spare.pop() if spare else f"flag{index}"
            table[pair] = h
            anchor = "A" if correct else "B"
            self.drawing[h] = (self.given[anchor][0], top + index)
        if len(self.drawing) > m + max(9, len(table)):
            raise AssertionError("Table exceeded the stock bound")
        if not self.given.items() <= self.drawing.items():
            raise AssertionError("A supplied individual moved")
        for (u, v), h in table.items():
            answer = self.squared(h, "A") < self.squared(h, "B")
            expected = self.squared(u, v) == (2 * gcd(self.a, self.b)) ** 2
            if answer != expected:
                raise AssertionError((self.given, u, v, answer))

    def check(self, u: Point, v: Point) -> None:
        """Check the verdict, protected input and cost bounds."""
        p, q = self.run()
        accept = self.compare(self.roles[p], self.roles[q], u, v)
        expected = self.squared(u, v) == (2 * gcd(self.a, self.b)) ** 2
        m = len(self.given)
        placements = 6 + self.updates
        if accept != expected or not self.given.items() <= self.drawing.items():
            raise AssertionError((self.given, u, v, accept))
        if (
            self.tests > 2 * (m + 4) * placements + 6 * (m + 6) + 1
            or self.writes > placements + 3
            or len(self.drawing) > m + 9
        ):
            raise AssertionError((self.tests, self.writes, self.drawing))


def exercise(a: int, b: int) -> None:
    """Include wrong common measures, occupied work sites and rotated segments."""
    n = a + b
    g = gcd(a, b)
    Verifier(a, b, {}).check("A", "X")
    Verifier(a, b, {}).check("X", "B")
    Verifier(a, b, {}).check_table()
    for u, v in (
        ((-n, 0), (-2 * n, 0)),
        ((3 * n, 0), (3 * n + g, 0)),
        ((4 * n - a, 0), (4 * n, 0)),
        ((2 * n, 0), (2 * n, g)),
        ((-1, 1), (-1, 2)),
        ((1, 1), (2, 2)),
    ):
        Verifier(a, b, {"U": u, "V": v}).check("U", "V")
        Verifier(a, b, {"U": u, "V": v}).check_table()
    # Hand the entire result of §6 to a new verifier.
    solver = Line(a, b)
    p, q = solver.run()
    extra = {i: (x, 0) for i, x in solver.pos.items() if i not in {"A", "X", "B"}}
    Verifier(a, b, extra).check(p, q)
    Verifier(a, b, extra).check_table()


if __name__ == "__main__":
    for left in range(1, 33):
        for right in range(1, 33):
            exercise(left, right)
    print(
        "Verified nine proposals and eight complete tables for each of 1,024 pairs of lengths."
    )
