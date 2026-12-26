"""Check the paper's line construction on integral input lengths.

Coordinates implement the geometry. Only the test harness calls gcd.
Only the answers to individual Similarity questions control the construction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import gcd
from typing import override

Point = str
STOCK = 9
PROBE_HELPERS = 4


@dataclass
class Line:
    """A run with fixed inputs and two reusable spare points."""

    a: int
    b: int
    pos: dict[Point, int] = field(default_factory=dict)
    reads: int = 0
    updates: int = 0
    phases: list[tuple[int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Reflect the inputs and prepare the two spare points."""
        if self.a <= 0 or self.b <= 0:
            raise ValueError("Arm lengths must be positive")
        self.pos.update({"A": 0, "X": self.a, "B": self.a + self.b})
        self.extend("T", "A", "B")
        for dest, src in [("L", "B"), ("M", "X"), ("R", "A")]:
            self.extend(dest, src, "T")
        self.park("Y", 0)
        self.park("Z", 1)

    def ask(self, x: Point, a: Point, b: Point) -> int:
        """Return -1 for a, +1 for b, 0 for a tie."""
        if x in {a, b} or a == b:
            raise AssertionError(self.pos)
        self.reads += 1
        left = abs(self.pos[x] - self.pos[a])
        right = abs(self.pos[x] - self.pos[b])
        return (left > right) - (left < right)

    def place(self, dest: Point, value: int) -> None:
        """Check vacancy and record a placement."""
        if value in self.pos.values():
            raise AssertionError(self.pos)
        if dest in self.pos:
            if dest in {"A", "X", "B", "T"}:
                raise AssertionError(self.pos)
            self.updates += 1
        self.pos[dest] = value

    def extend(self, dest: Point, a: Point, b: Point) -> None:
        """Place the destination by the two midpoint ties."""
        if dest in {a, b} or a == b:
            raise AssertionError(self.pos)
        self.place(dest, 2 * self.pos[b] - self.pos[a])

    def halve(self, dest: Point, a: Point, b: Point) -> None:
        """Place the destination by the two midpoint ties."""
        if dest in {a, b} or a == b:
            raise AssertionError(self.pos)
        total = self.pos[a] + self.pos[b]
        if total % 2:
            raise AssertionError(self.pos)
        self.place(dest, total // 2)

    def park(self, spare: Point, slot: int) -> None:
        """Return any retired individual to the vacant parking position."""
        self.extend(spare, "B" if slot == 0 else "T", "A")

    def run(self) -> tuple[Point, Point]:
        """Return the roles of a segment of greatest common measure."""
        u, c, v = "L", "M", "R"
        y, z = "Y", "Z"
        while True:
            slot = 0
            side = self.ask(c, u, v)
            if side == 0:
                return u, c
            if side == 1:
                u, v = v, u
            # Orient the shorter arm toward u. The vacant slot follows y.
            self.phases.append(
                (abs(self.pos[u] - self.pos[c]), abs(self.pos[v] - self.pos[c]))
            )
            self.extend(y, u, c)
            half = self.ask(y, c, v)
            if half == 1:
                self.park(u, slot)
                u, c, y = c, y, u
                continue
            # Double y while the new position is strictly inside the long arm.
            while half == -1:
                self.extend(z, c, y)
                self.park(y, slot)
                y, z = z, y
                slot = 1 - slot
                half = self.ask(y, c, v)
            if half == 0:
                return u, c
            # Fold v back across y when necessary, then halve the scale.
            while True:
                if self.ask(c, y, v) == -1:
                    self.extend(z, v, y)
                    self.park(v, 1 - slot)
                    v, z = z, v
                if self.ask(c, u, y) == 0:
                    self.park(y, slot)
                    if slot == 1:
                        y, z = z, y
                    break
                if self.ask(v, c, y) == 0:
                    return u, c
                self.halve(z, c, y)
                self.park(y, slot)
                y, z = z, y
                slot = 1 - slot

    def verify(self) -> int:
        """Check the postcondition and return the work count."""
        p, q = self.run()
        unit = gcd(self.a, self.b)
        if abs(self.pos[p] - self.pos[q]) != unit:
            raise AssertionError(self.pos)
        if len(self.pos) != STOCK:
            raise AssertionError(self.pos)
        if (self.pos["A"], self.pos["X"], self.pos["B"]) != (
            0,
            self.a,
            self.a + self.b,
        ):
            raise AssertionError(self.pos)
        creations = len(self.pos) - 3
        imposed = 2 * (self.updates + creations)
        return self.reads + imposed + creations


def check_first_cut(k: int) -> None:
    """Run §6 after k left bisections, keeping every earlier mark from §8.6."""
    end = 2**k
    right = end
    marks: dict[Point, int] = {}
    for i in range(1, k):
        right //= 2
        marks[f"H{i}"] = right
    # The last bisection creates X. The solver starts with k+2 individuals.
    line = Line(right // 2, end - 1, pos=marks.copy())
    p, q = line.run()
    if not marks.items() <= line.pos.items() or abs(line.pos[p] - line.pos[q]) != 1:
        raise AssertionError(line.pos)
    creations = len(line.pos) - (k + 2)
    imposed = 2 * (creations + line.updates)
    work = line.reads + imposed + creations
    actual = (line.reads, line.updates, imposed, creations, work, len(line.pos))
    if actual != (4 * k - 2, 4 * k - 3, 8 * k + 6, 6, 4 * (3 * k) + 10, k + 8):
        raise AssertionError((k, actual))


def directions(p: int, q: int) -> list[int]:
    """Write the fixed instructions for a chosen ratio before the run."""
    plan = []
    while p != q:
        if p < q:
            plan.append(-1)
            q -= p
        else:
            plan.append(1)
            p -= q
    return plan


class ProfileLine(Line):
    """Execute §10.4, starting with the three supplied individuals alone."""

    def __post_init__(self) -> None:
        """Keep the three protected inputs without preparing helpers."""
        self.pos.update({"A": 0, "X": self.a, "B": self.a + self.b})

    def reflect(self, a: Point, b: Point) -> Point:
        """Create a fresh reflection using both midpoint ties."""
        dest = f"H{len(self.pos)}"
        self.extend(dest, a, b)
        return dest

    def ray(self, end: Point, count: int) -> Point:
        """Extend the first copy outward to the specified count."""
        previous = "X"
        for _ in range(count - 1):
            previous, end = end, self.reflect(previous, end)
        return end

    def solve_for(self, p: int, q: int, plan: list[int]) -> tuple[Point, Point]:
        """Use the prescribed steps on a tie and read each choice otherwise."""
        left, right = self.ray("A", q), self.ray("B", p)
        tie = self.ask("X", left, right) == 0
        steps = iter(plan)
        u, c, v = "A", "X", "B"
        while True:
            side = next(steps, 0) if tie else self.ask(c, u, v)
            if side == 0:
                return u, c
            if side < 0:
                u, c = c, self.reflect(u, c)
            else:
                c, v = self.reflect(v, c), c


@dataclass
class Recorder(Line):
    """Write the placements of §6 for one target before execution."""

    script: list[tuple[bool, Point, Point, Point]] = field(default_factory=list)

    @override
    def extend(self, dest: Point, a: Point, b: Point) -> None:
        """Record a reflection."""
        super().extend(dest, a, b)
        self.script.append((False, dest, a, b))

    @override
    def halve(self, dest: Point, a: Point, b: Point) -> None:
        """Record a midpoint."""
        super().halve(dest, a, b)
        self.script.append((True, dest, a, b))


def midpoint_plan(numerator: int, k: int) -> list[bool]:
    """Write midpoint choices for numerator divided by two to the k."""
    while numerator % 2 == 0:
        numerator //= 2
        k -= 1
    return [bool(numerator & (1 << i)) for i in range(k)]


def probe(line: ProfileLine, end: Point, plan: list[bool]) -> Point:
    """Alternate helpers, starting from X and averaging toward X or end."""
    current = "X"
    for step, high in enumerate(plan):
        dest = f"{end}{step % 2}"
        line.halve(dest, current, end if high else "X")
        current = dest
    return current


def check_probes(p: int, q: int) -> int:
    """Compile once, then check the tie script and both adaptive branches."""
    k = (p + q - 1).bit_length()
    left = midpoint_plan(q, k)
    right = midpoint_plan(p, k)
    target = Recorder(p, q)
    result = target.run()
    for a in range(1, 17):
        for b in range(1, 17):
            line = ProfileLine(a << k, b << k)
            u, v = probe(line, "A", left), probe(line, "B", right)
            helpers = len(line.pos) - 3
            if helpers > PROBE_HELPERS or helpers + line.updates != len(left) + len(
                right
            ):
                raise AssertionError(line)
            if line.ask("X", u, v) == 0:
                for half, dest, first, second in target.script:
                    (line.halve if half else line.extend)(dest, first, second)
                i, j = result
            else:
                Line.__post_init__(line)
                i, j = line.run()
            normal = Line(line.a, line.b)
            normal.run()
            reads = 1 if a * q == b * p else 1 + normal.reads
            if abs(line.pos[i] - line.pos[j]) != gcd(line.a, line.b):
                raise AssertionError((p, q, line))
            if (line.reads, len(line.pos), line.updates + helpers) != (
                reads,
                STOCK + helpers,
                normal.updates + len(left) + len(right),
            ):
                raise AssertionError((p, q, line))
    return 16 * 16


def check_profiles() -> int:
    """Check the returned segment, protected roles and action counts."""
    cases = 0
    for p in range(1, 16):
        for q in range(1, 17 - p):
            if gcd(p, q) != 1:
                continue
            plan = directions(p, q)
            for a in range(1, 33):
                for b in range(1, 33):
                    line = ProfileLine(a, b)
                    i, j = line.solve_for(p, q, plan)
                    if abs(line.pos[i] - line.pos[j]) != gcd(a, b):
                        raise AssertionError((p, q, line))
                    if (line.pos["A"], line.pos["X"], line.pos["B"]) != (0, a, a + b):
                        raise AssertionError(line.pos)
                    count = len(directions(a, b))
                    reads = 1 if a * q == b * p else count + 2
                    if (line.reads, line.updates, len(line.pos) - 3) != (
                        reads,
                        0,
                        p + q - 2 + count,
                    ):
                        raise AssertionError((p, q, line))
                    cases += 1
    return cases


if __name__ == "__main__":
    for a in range(1, 129):
        for b in range(1, 129):
            Line(a, b).verify()
    for a, b, reads, updates, work in (
        (34, 21, 14, 13, 58),
        (5, 34, 17, 19, 73),
        (1, 1024, 11, 19, 67),
    ):
        line = Line(a, b)
        actual = line.verify()
        if (line.reads, line.updates, actual) != (reads, updates, work):
            raise AssertionError((line, actual))
    print("Verified all 16,384 ordered pairs of lengths from 1 through 128.")
    for exponent in range(2, 129):
        check_first_cut(exponent)
    print("Verified counts with retained bisection marks for k from 2 through 128.")
    print(
        f"Verified {check_profiles():,} executions of the one-read test and its continuations."
    )

    probes = sum(
        check_probes(p, q)
        for p in range(1, 16)
        for q in range(1, 17 - p)
        if gcd(p, q) == 1
    )
    print(f"Verified {probes:,} executions with the four-helper midpoint test.")
