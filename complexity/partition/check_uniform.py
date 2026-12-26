"""Check the uniform counter, its costs and the finite search for short trees."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import factorial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from complexity.partition.check_partition import (
        Lengths,
        Mask,
    )

if TYPE_CHECKING or __package__:
    from complexity.partition.check_partition import (
        Line,
        groups,
        require,
        sign,
    )
else:
    from check_partition import Line, groups, require, sign

MAIN = 12
CARRY = 18
STOCK = 23


class Counter(Line):
    """Use the group of internal cuts without indexing it or reading its size."""

    def __init__(self, lengths: Lengths) -> None:
        """Give the test drawing enough dyadic precision for the longest stack."""
        super().__init__(lengths)
        scale = 1 << (len(lengths) + 1)
        self.cuts = [p * scale for p in self.cuts]
        self.fixed = {p * scale for p in self.fixed}
        self.b = self.cuts[-1]
        self.inside = frozenset(self.cuts[1:-1])
        self.scans = self.removed = self.added = self.restored = self.empty = 0
        self.used_carry = False
        two = self.reflect("2", self.a, self.b)
        y = self.reflect("Y", self.a, two)
        eight = self.reflect("8", self.a, y)
        self.reflect("Q", eight, self.a)

    def setup_counter(self) -> None:
        """Complete the setup after the four placements shared with §12."""
        two, eight = self.points["2"], self.points["8"]
        left = self.reflect("-2", two, self.a)
        h = self.reflect("H", self.a, left)
        five = self.reflect("-5", self.b, left)
        self.midpoint("Z", h, five)
        prev = self.reflect("9", five, two)
        before = eight
        for label in range(10, 22):
            before, prev = prev, self.reflect(str(label), before, prev)
        for base in (MAIN, CARRY):
            self.midpoint(
                f"X{base}", self.points[str(base)], self.points[str(base + 1)]
            )

    def ask(self, subject: int, first: int, second: int) -> int:
        """Read a ternary answer on three distinct roles."""
        require(first != second and subject not in {first, second}, "Illegal read")
        self.reads += 1
        return sign(abs(subject - first) - abs(subject - second))

    def successor(self) -> int | None:
        """Test every internal candidate against the cursor and all other cuts."""
        q, eight = self.points["Q"], self.points["8"]
        result = None
        self.scans += 1
        for y in self.inside:
            ok = self.ask(y, q, eight) > 0
            for z in self.inside - {y}:
                later = self.ask(z, q, eight) > 0
                closer = self.ask(self.a, z, y) < 0
                ok &= not (later and closer)
            if ok:
                require(result is None, "Multiple successors")
                result = y
        return result

    def top(self, base: int) -> int | None:
        """Read the exposed choice, returning None on the empty tie."""
        answer = self.ask(
            self.points[f"X{base}"], self.points[str(base)], self.points[str(base + 1)]
        )
        return None if answer == 0 else int(answer < 0)

    def mirror(self, base: int) -> int:
        """Move the scratch individual into the interval just left of the base."""
        return self.reflect(
            str(base + 3), self.points[f"X{base}"], self.points[str(base)]
        )

    def push(self, base: int, bit: int) -> None:
        """Prepend one choice to a stack."""
        self.midpoint(f"X{base}", self.mirror(base), self.points[str(base + 2 - bit)])

    def pop(self, base: int, bit: int) -> None:
        """Remove the choice that the last paid inspection found."""
        self.reflect(f"X{base}", self.points[str(base + bit - 2)], self.mirror(base))

    def adjust(self, first: int, second: int) -> None:
        """Change Y by the signed displacement from first to second."""
        h = self.midpoint("H", self.points["Y"], second)
        self.reflect("Y", first, h)
        self.reflect("H", self.a, self.points["-2"])

    def run(self) -> bool:
        """Count until a tie or overflow, without consulting the test counters."""
        self.setup_counter()
        return self.count_from_empty()

    def count_from_empty(self) -> bool:
        """Start with the landmarks and both empty stacks already in place."""
        self.used_carry = False
        while True:
            previous = self.a
            while True:
                end = self.successor()
                if end is None:
                    return False
                bit = self.top(MAIN)
                if bit is not None:
                    self.pop(MAIN, bit)
                else:
                    self.empty += 1
                self.reflect("Q", self.points["8"], end)
                if bit != 1:
                    self.added += 1
                    self.push(MAIN, 1)
                    self.adjust(previous, end)
                    break
                self.removed += 1
                self.used_carry = True
                self.push(CARRY, 0)
                self.adjust(end, previous)
                previous = end
            self.reflect("Q", self.points["8"], self.a)
            while self.top(CARRY) is not None:
                self.restored += 1
                self.pop(CARRY, 0)
                self.push(MAIN, 0)
            if self.ask(self.a, self.points["Y"], self.points["Z"]) == 0:
                return True

    def check_costs(self, m: int, *, solved: bool) -> None:
        """Validate the action counts, including the last failed scan."""
        flips = self.added + self.removed
        require(self.scans == flips + int(not solved), "Scan count")
        require(self.scans <= 2 ** (m + 1) - 1, "Too many scans")
        reads = self.scans * (2 * m * m - m) + flips + self.restored + 2 * self.added
        changes = 8 * flips - 2 * self.empty + self.added + 4 * self.restored
        require(
            self.costs() == (reads, 2 * (STOCK + changes), STOCK, changes),
            "Counter cost",
        )
        self.check_worst_case(m, solved=solved)

    def check_worst_case(self, m: int, *, solved: bool) -> None:
        """Compare actual counts to §10's predictions from size alone."""
        a = 2**m - 1
        scan = 2 * m**2 - m
        scan_reads = (2 * a + 1) * scan
        worst = (scan_reads + 5 * a - m, 46 + 42 * a - 12 * m, STOCK, 21 * a - 6 * m)
        actual = self.costs()
        if solved:
            require(
                all(x <= bound for x, bound in zip(actual, worst, strict=True)),
                "Successful run exceeded a worst-case budget",
            )
            return
        require(self.added == self.removed == a, "Early failure")
        require(self.empty == m and self.restored == a - m, "Final carry")
        require(actual == worst, "Worst-case costs")
        reads, decisions, creations, _ = actual
        work = reads + decisions + creations
        require(work == scan_reads + 47 * a + 69 - 13 * m, "Worst-case work")
        require(
            42 * (reads - scan + m) == (2 * scan + 5) * (decisions - 46 + 12 * m),
            "Read and decision relationship",
        )
        layers = self.scans + work - scan_reads
        require(layers == 49 * a + 70 - 13 * m, "One layer per scan")

    def decode(self) -> int:
        """Independently decode the final stack outside the run's budget."""
        x = self.points[f"X{MAIN}"] - self.points[str(MAIN)]
        result = 0
        for i in range(len(self.cuts) - 2):
            if 2 * x == self.b:
                break
            bit = int(2 * x < self.b)
            result += bit << i
            x = (2 - bit) * self.b - 2 * x
        require(2 * x == self.b, "Invalid output")
        return result


def check_counter(lengths: Lengths) -> None:
    """Compare the report with the first balanced nonzero mask in numeric order."""
    m = len(lengths) - 1
    expected = next(
        (
            i
            for i in range(1, 2**m)
            if 2 * sum(x for j, x in enumerate(lengths) if i & (1 << j)) == sum(lengths)
        ),
        None,
    )
    counter = Counter(lengths)
    solved = counter.run()
    counter.check_costs(m, solved=solved)
    require(solved == (expected is not None), "Decision")
    if solved:
        require(counter.decode() == expected, "Witness")


def response(query: Mask, row: Lengths) -> int:
    """Evaluate an integer test case in the finite synthesis check."""
    return sign(sum(a * b for a, b in zip(query, row, strict=True)))


@dataclass(frozen=True)
class Tree:
    """An instruction with three continuations or a terminal report."""

    mask: Mask
    children: tuple[Tree, ...] = ()


def leaf(rows: list[Lengths], answers: list[Mask]) -> Tree | None:
    """Find a report for every surviving row, with an empty mask for no."""
    if not rows:
        return Tree(())
    first = [a for a in answers if response(a, rows[0]) == 0]
    if not first:
        if all(response(a, row) for row in rows for a in answers):
            return Tree(())
        return None
    return next(
        (Tree(a) for a in first if all(response(a, row) == 0 for row in rows)), None
    )


def synthesize(
    rows: list[Lengths], queries: list[Mask], answers: list[Mask], depth: int
) -> Tree | None:
    """Try each next instruction and require success on every child."""
    report = leaf(rows, answers)
    if report is not None:
        return report
    if depth == 0:
        return None
    for query in queries:
        children: list[list[Lengths]] = [[], [], []]
        for row in rows:
            children[1 + response(query, row)].append(row)
        if any(len(child) == len(rows) for child in children):
            continue
        branches = []
        for child in children:
            branch = synthesize(child, queries, answers, depth - 1)
            if branch is None:
                break
            branches.append(branch)
        else:
            return Tree(query, tuple(branches))
    return None


def check_synthesis(n: int) -> tuple[int, Tree]:
    """Find the least group-comparison depth on the small integer grid."""
    rows = list(product(range(1, factorial(n) + 1), repeat=n))
    answers: list[Mask] = [(*m, -1) for m in product((-1, 1), repeat=n - 1) if 1 in m]
    queries = list(product((-1, 0, 1), repeat=n))
    for depth in range(len(answers) + 1):
        tree = synthesize(rows, queries, answers, depth)
        if tree is not None:
            return depth, tree
    raise ValueError("No tree found")


def dispatch(line: Counter, trees: list[tuple[int, Tree]]) -> bool:
    """Execute §12, retaining the successful roles in scan order."""
    bound = [line.a]
    for _ in range(len(trees) + 1):
        end = line.successor()
        if end is None:
            break
        bound.append(end)
        line.reflect("Q", line.points["8"], end)
    else:
        line.reflect("Q", line.points["8"], line.a)
        return line.run()
    line.cuts = [*bound, line.b]
    right = line.points["R"] = line.points.pop("2")
    line.points["H1"] = line.points.pop("Y")
    left = line.reflect("L", right, line.a)
    line.reflect("Y1", left, right)
    line.park(-1)
    depth, node = trees[len(bound) - 2]
    before = line.reads
    while node.children:
        answer = line.compare(groups(node.mask, 1), groups(node.mask, -1))
        node = node.children[answer + 1]
    require(line.reads - before <= depth, "Tree depth")
    return bool(node.mask)


def check_dispatch(trees: list[tuple[int, Tree]]) -> int:
    """Check both branches of the cutoff algorithm, including the stock cap."""
    count = 0
    for n in range(2, len(trees) + 3):
        for row in product(range(1, 8), repeat=n):
            line = Counter(row)
            expected = any(response(q, row) == 0 for q in product((-1, 1), repeat=n))
            require(dispatch(line, trees) == expected, "Cutoff decision")
            stock = 8 if n <= len(trees) + 1 else STOCK
            require(len(line.points) == stock, "Cutoff stock")
            count += 1
    return count


def main() -> None:
    """Exercise successes, overflows, duplicate lengths and long carries."""
    cases = 0
    for n in range(2, 7):
        for row in product(range(1, 4), repeat=n):
            check_counter(row)
            cases += 1
    for n in range(2, 11):
        check_counter((1,) * (n - 1) + (n - 1,))
        check_counter((1,) * (n - 1) + (n,))
        cases += 2
    trees = [check_synthesis(n) for n in (2, 3)]
    depths = [d for d, _ in trees]
    executions = check_dispatch(trees)
    print(
        f"Checked {cases} counter runs and {executions} cutoff runs. Minimum comparison depths for 2 and 3 pieces: {depths}"
    )


if __name__ == "__main__":
    main()
