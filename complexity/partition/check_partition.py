"""Execute the placements and check the separating families in the paper.

All coordinates in this external test are doubled so that a midpoint can
lie halfway between consecutive integer positions. Endpoints and ranges
are indexed from zero. A range [i,j) uses the two cuts at i and j.
"""

from __future__ import annotations

from itertools import accumulate, pairwise, product

type Lengths = tuple[int, ...]
type Mask = tuple[int, ...]
type Runs = list[tuple[int, int]]


def require(condition: bool, message: str) -> None:  # ruff: ignore[boolean-type-hint-positional-argument] - assertion helper
    """Keep the checks enabled even with Python optimization."""
    if not condition:
        raise ValueError(message)


def groups(mask: Mask, side: int) -> Runs:
    """Collect the maximal consecutive pieces assigned to one side."""
    boundaries = [
        i
        for i, (a, b) in enumerate(pairwise((0, *mask, 0)))
        if (a == side) != (b == side)
    ]
    return list(zip(boundaries[::2], boundaries[1::2], strict=True))


def sign(value: int) -> int:
    """Return a ternary answer."""
    return (value > 0) - (value < 0)


def preparation(lengths: Lengths) -> set[int]:
    """Build the requested prefixes, retaining every intermediate position."""
    placed = {0, 2}
    for target in accumulate(lengths):
        x = 2
        for digit in f"{target:b}"[1:]:
            x *= 2
            placed.add(x)
            if digit == "1":
                middle = (x + 2) // 2
                x = 2 * middle
                placed.update((middle, x))
        require(x == 2 * target, "Wrong prefix")
    limit = sum(lengths)
    require(max(placed) == 2 * limit, "Preparation left the input")
    require(
        len(placed) - 2 <= 3 * len(lengths) * (limit.bit_length() - 1),
        "Preparation cost",
    )
    return placed


class Line:
    """Protect input roles and track the position and cost of each helper."""

    def __init__(self, lengths: Lengths) -> None:
        """Retain bystanders from the input construction too."""
        self.fixed = preparation(lengths)
        self.cuts = [2 * x for x in accumulate(lengths, initial=0)]
        self.a, self.b = self.cuts[0], self.cuts[-1]
        self.points: dict[str, int] = {}
        self.reads = self.decisions = self.updates = 0

    def place(self, role: str, p: int, h: int, q: int, target: int) -> int:
        """Check both ties and all distinctness requirements."""
        require(p != h and q not in {p, h}, "Repeated participant")
        require(
            abs(p - h) == abs(q - h) and 2 * abs(h - p) == abs(q - p), "Missing tie"
        )
        occupied = self.fixed.union(self.points.values())
        require(target not in occupied, f"Collision at {target} placing {role}")
        require({p, h, q} - occupied == {target}, "Unconstructed operand")
        require(self.points.get(role) not in {p, h, q}, "Target used as operand")
        self.updates += int(role in self.points)
        self.points[role] = target
        self.decisions += 2
        return target

    def midpoint(self, role: str, p: int, q: int) -> int:
        """Place a midpoint by its two ties."""
        h = (p + q) // 2
        return self.place(role, p, h, q, h)

    def reflect(self, role: str, p: int, h: int) -> int:
        """Reflect the first operand across the second."""
        q = 2 * h - p
        return self.place(role, p, h, q, q)

    def costs(self) -> tuple[int, int, int, int]:
        """Return R, F, C and U in that order."""
        return self.reads, self.decisions, len(self.points), self.updates

    def verify(self, runs: Runs) -> bool:
        """Execute the three-helper verifier without the one-switch shortcut."""
        base = self.reflect("T", self.a, self.b)
        y = base
        for i, j in runs:
            h = self.midpoint("H", y, self.cuts[j])
            y = self.reflect("Y", self.cuts[i], h)
        self.reads += 1
        return 2 * abs(y - base) == abs(base - self.b)

    def park(self, side: int) -> None:
        """Restore the pair assigned to this side."""
        right, left = self.points["R"], self.points["L"]
        if side > 0:
            self.reflect("H1", left, self.b)
            self.reflect("Y1", left, right)
        else:
            self.reflect("H-1", self.a, left)
            self.reflect("Y-1", self.b, left)

    def setup(self) -> None:
        """Place two bases and four parked helpers."""
        right = self.reflect("R", self.a, self.b)
        self.reflect("L", right, self.a)
        self.park(1)
        self.park(-1)

    def compare(self, positive: Runs, negative: Runs) -> int:
        """Walk both ways, read once and restore all used roles."""
        ends = []
        for side, runs, base in ((1, positive, "R"), (-1, negative, "L")):
            y = self.points[base]
            for i, j in runs:
                u, v = (i, j) if side > 0 else (j, i)
                h = self.midpoint(f"H{side}", y, self.cuts[v])
                y = self.reflect(f"Y{side}", self.cuts[u], h)
            ends.append(abs(y - self.a))
        self.reads += 1
        answer = sign(ends[0] - ends[1])
        if positive:
            self.park(1)
        if negative:
            self.park(-1)
        return answer

    def parallel(self, runs: Runs, count: int) -> bool:
        """Serialize independent groups and merge rounds from §§4.2 and 4.3."""
        grid = {0: self.a, 1: self.b}
        power = 1
        while power < 16 * count + 8:
            grid[2 * power] = self.reflect(f"T{2 * power}", self.a, grid[power])
            power *= 2
        for step in (2**i for i in range(power.bit_length() - 2, 2, -1)):
            for i in range(step, power, 2 * step):
                if i not in grid:
                    grid[i] = self.midpoint(f"T{i}", grid[i - step], grid[i + step])
        active = []
        for j in range(1, count + 1):
            base = 16 * j + 8
            y = grid[base]
            first = (j - 1) * len(runs) // count
            stop = j * len(runs) // count
            for start, end in runs[first:stop]:
                h = self.midpoint(f"H{base}", y, self.cuts[end])
                y = self.reflect(f"Y{base}", self.cuts[start], h)
            active.append(base)
        while len(active) > 1:
            for i, j in zip(active[::2], active[1::2], strict=False):
                h = self.midpoint(f"M{j}", self.points[f"Y{i}"], self.points[f"Y{j}"])
                self.reflect(f"Y{i}", grid[j], h)
                self.reflect(f"Y{j}", grid[j], self.a)
                self.reflect(f"M{j}", grid[j], self.b)
            active = active[::2]
        left = self.reflect("minus", self.b, self.a)
        half = self.midpoint("half", self.a, grid[24])
        test = self.reflect("test", left, half)
        require(len(self.points) <= 13 * count, "Parallel stock")
        self.reads += 1
        return 2 * abs(self.points["Y24"] - grid[24]) == abs(test - grid[24])


def check_input(lengths: Lengths) -> int:
    """Compare every signed sum to its arithmetic value on this input."""
    line = Line(lengths)
    line.setup()
    parked = line.points.copy()
    comparisons = additions = sides = 0
    for mask in product((-1, 0, 1), repeat=len(lengths)):
        plus, minus = groups(mask, 1), groups(mask, -1)
        expected = sign(sum(a * b for a, b in zip(lengths, mask, strict=True)))
        require(line.compare(plus, minus) == expected, "Comparison failed")
        require(line.points == parked, "Wrong restoration")
        comparisons += 1
        additions += len(plus) + len(minus)
        sides += int(bool(plus)) + int(bool(minus))
        if mask[0] == 1 and minus and 0 not in mask:
            runs = min(plus, minus, key=len)
            r = len(runs)
            switches = sum(a != b for a, b in pairwise(mask))
            require(r == (switches + 1) // 2, "Switch count")
            verifier = Line(lengths)
            require(verifier.verify(runs) == (expected == 0), "Verification failed")
            require(verifier.costs() == (1, 2 + 4 * r, 3, 2 * r - 2), "Verifier cost")
            require(
                Line(lengths).parallel(runs, r) == (expected == 0), "Parallel check"
            )
    writes = 2 * (additions + sides)
    require(line.costs() == (comparisons, 12 + 2 * writes, 6, writes), "Search cost")
    return comparisons


def check_unique(n: int) -> None:
    """Force each canonical report and test uniqueness up to exchange."""
    masks = [m for m in product((-1, 1), repeat=n) if m[0] == 1 and -1 in m]
    for mask in masks:
        a, b = mask.count(1), mask.count(-1)
        x = [b if side == 1 else 1 for side in mask]
        x[mask.index(-1)] += b * (a - 1)
        answers = [
            m for m in masks if sum(u * v for u, v in zip(x, m, strict=True)) == 0
        ]
        require(answers == [mask], "Wrong forced answer")


def check_grid(k: int, variables: int) -> None:
    """Check no instances and distinct sign records for the separating shares."""
    g = 2 ** (k + 1)
    signs = set()
    fixed = [2**i for i in range(1, k + 1)]
    for q in product(range(1, 2 ** (k - 1) + 1), repeat=variables):
        v = 2 * sum(q)
        lengths = [*fixed, g, *(2 * x for x in q), v + 4]
        half = g + v + 1
        require(
            sum(lengths) == 2 * half
            and half % 2 == 1
            and all(x % 2 == 0 for x in lengths),
            "Parity",
        )
        signs.add(
            tuple(sign(g + v - 2 * x + 2 * s - half) for x in q for s in range(2**k))
        )
    require(len(signs) == 2 ** ((k - 1) * variables), "Missing grid separation")


def main() -> None:
    """Run exhaustive short cases and longer reductions with odd-sized rounds."""
    cases = sum(
        check_input(x) for n in range(2, 6) for x in product(range(1, 4), repeat=n)
    )
    cases += check_input((2, 3, 4, 5))
    for r in range(1, 34):
        runs = [(2 * i, 2 * i + 1) for i in range(r)]
        for last in (1, 2):
            x = (1,) * (2 * r - 1) + (last,)
            for count in range(1, r + 1):
                require(Line(x).parallel(runs, count) == (last == 1), "Long reduction")
    for n in range(2, 10):
        check_unique(n)
    for k in range(2, 6):
        check_grid(k, 3)
    print(
        f"Checked {cases} comparisons, both verifiers, unique solutions and separating families."
    )


if __name__ == "__main__":
    main()
