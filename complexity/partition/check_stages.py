"""Exercise the three-stage constructions and handoffs of §§13-15."""

from itertools import accumulate, product
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from complexity.partition.check_partition import Lengths, Line, Mask, require
    from complexity.partition.check_uniform import CARRY, MAIN, STOCK, Counter
else:
    from check_partition import Lengths, Line, Mask, require
    from check_uniform import CARRY, MAIN, STOCK, Counter


class Builder(Line):
    """Start at A and E, retaining every helper in doubled coordinates."""

    def __init__(self) -> None:
        """Start the ruler at one unit."""
        super().__init__((1,))

    def ruler(self, last: int) -> None:
        """Extend by single units."""
        for i in range(2, last + 1):
            self.reflect(str(i), 2 * (i - 2), 2 * (i - 1))

    def add_length(self, start: int, length: int) -> int:
        """Expand the two placements, reusing known roles in a specified list."""
        middle = (start + length) // 2
        if middle not in self.fixed and middle not in self.points.values():
            self.midpoint(f"h{middle}", start, length)
        end = start + length
        if end not in self.fixed and end not in self.points.values():
            self.reflect(f"p{end}", self.a, middle)
        return end


def check_ruler(p: int, choices: tuple[int, ...]) -> None:
    """Build a separating no input from one ruler and the selected steps."""
    size = 2**p
    g = 4 * size
    line = Builder()
    line.ruler(2 * g - 2)
    y = 2 * (2 * g - 2)
    for q in choices:
        y = line.add_length(y, 4 * q)
    line.reflect("B", 2 * (2 * g - 6), y)
    pieces = [
        *(2**i for i in range(1, p + 2)),
        g,
        *(2 * q for q in choices),
        2 * sum(choices) + 4,
    ]
    cuts = [2 * i for i in accumulate(pieces, initial=0)]
    require(set(cuts) <= line.fixed.union(line.points.values()), "Missing cut")
    require(line.points["B"] == cuts[-1] and sum(pieces) % 4 != 0, "Last reflection")
    require(len(line.points) <= 10 * size - 2, "Ruler budget")


def check_alternating(r: int) -> None:
    """Build the unique alternating division with only linearly many placements."""
    line = Builder()
    line.ruler(r)
    y = 0
    for _ in range(r - 1):
        y = line.add_length(y, 2 * r)
        y = line.add_length(y, 2)
    line.add_length(y, 2 * r)
    multiple = 2 * r
    for _ in range(r - 1):
        multiple = line.add_length(multiple, 2 * r)
    end = line.add_length(multiple, multiple)
    require(end == 4 * r * r and len(line.points) <= 7 * r, "Alternating budget")


def check_flag(m: int, *, yes: bool) -> None:
    """Verify the restricted two-request family and both verdicts."""
    line = Builder()
    # Use four times the usual doubled coordinates for this check.
    line.fixed = {0, 8, 2 if yes else 6}
    line.b = 8
    for i in range(2, m + 1):
        line.reflect(str(i), 8 * (i - 2), 8 * (i - 1))
    flag = 2 if yes else 6
    line.reads += 1
    source = 0 if abs(flag) < abs(flag - line.b) else line.b
    end = line.reflect("B", source, 8 * m)
    require(line.costs() == (1, 2 * m, m, 0), "Flag construction")
    result = 8 * m == abs(end - 8 * m)
    require(result == yes and result == (end % 16 == 0), "Flag solver")
    for report in (True, False):
        accept = (abs(end - 8 * m) == 8 * m) == report
        require(accept == (yes == report), "Flag verification")


class Handoff(Counter):
    """Keep the fixed landmarks and erase all evidence except the requested output."""

    def reset(self, *, solved: bool, keep_witness: bool) -> None:
        """Reset on the terminal branch, using a single flag for the first increment."""
        if solved:
            self.reflect("Y", self.a, self.points["2"])
            if not keep_witness:
                self.midpoint("X12", self.points["12"], self.points["13"])
        else:
            self.reflect("Q", self.points["8"], self.a)
            self.midpoint("X18", self.points["18"], self.points["19"])
        self.reflect("15", self.points["13"], self.points["14"])
        if self.used_carry:
            self.reflect("21", self.points["19"], self.points["20"])

    def verify_stack(self) -> bool:
        """Check a proposed stack without changing its mark or trusting any sum."""
        if self.top(MAIN) is None:
            return False
        copy = self.reflect("21", self.points["X12"], self.points["14"])
        self.reflect("X18", copy, self.points["17"])
        previous = self.a
        while (bit := self.top(CARRY)) is not None:
            end = self.successor()
            if end is None:
                return False
            self.reflect("Q", self.points["8"], end)
            self.pop(CARRY, bit)
            if bit:
                self.adjust(previous, end)
            previous = end
        return self.ask(self.a, self.points["Y"], self.points["Z"]) == 0


def check_witness(board: Handoff, m: int, bits: Mask, *, valid: bool) -> None:
    """Check all costs and preservation of the proposed mark."""
    x = board.points["X12"]
    r, f, c, u = board.costs()
    require(board.verify_stack() == valid, "Stack verdict")
    require(board.points["X12"] == x, "Lost proposal")
    d = len(bits)
    reads = d * (2 * m * m - m + 1) + 3 if d else 1
    changes = 2 + 3 * d + 3 * sum(bits) if d else 0
    require(
        board.costs() == (r + reads, f + 2 * changes, c, u + changes), "Stack costs"
    )
    if d:
        work = sum(board.costs()[:3]) - (r + f + c)
        require(work == d * (2 * m * m - m + 7) + 6 * sum(bits) + 7, "Witness work")


def check_proposals(lengths: Lengths) -> int:
    """Supply arbitrary witnesses including empty, false and padded choices."""
    m = len(lengths) - 1
    count = 0
    for d in range(m + 1):
        for bits in product((0, 1), repeat=d):
            line = Handoff(lengths)
            line.setup_counter()
            for bit in reversed(bits):
                line.push(MAIN, bit)
            if bits:
                line.reflect("15", line.points["13"], line.points["14"])
            selected = sum(lengths[i] * b for i, b in enumerate(bits))
            check_witness(line, m, bits, valid=2 * selected == sum(lengths))
            count += 1
    return count


def check_success(lengths: Lengths) -> None:
    """Check the bills derived from the first successful increment."""
    witness = Handoff(lengths)
    require(witness.run(), "Unstable decision")
    word = witness.decode()
    d, h = word.bit_length(), word.bit_count()
    m = len(lengths) - 1
    scan = 2 * m * m - m
    require(word == witness.added and witness.empty == d, "Carry lengths")
    reads = (2 * word - h) * scan + 5 * word - 2 * h
    changes = 21 * word - 12 * h - 2 * d
    work = (2 * word - h) * scan + 47 * word - 26 * h - 4 * d + 69
    require(witness.reads == reads and witness.updates == changes, "Success counts")
    require(sum(witness.costs()[:3]) == work, "Success work")
    bits = tuple(int(bit) for bit in reversed(f"{word:b}"))
    witness.reset(solved=True, keep_witness=True)
    check_witness(witness, len(lengths) - 1, bits, valid=True)


def check_handoff(lengths: Lengths) -> None:
    """Compare a second independent decision with the initial run on the same stock."""
    line = Handoff(lengths)
    solved = line.run()
    if solved:
        check_success(lengths)
    r, f, _, u = line.costs()
    first_success = solved and line.added == 1
    line.reset(solved=solved, keep_witness=False)
    initial = Handoff(lengths)
    initial.setup_counter()
    require(line.points == initial.points, "Reset left evidence")
    require(line.count_from_empty() == solved, "Independent verdict")
    resets = 3 if first_success else 4
    require(
        line.costs() == (2 * r, 2 * f - 46 + 2 * resets, STOCK, 2 * u + resets),
        "Combined budget",
    )


def check_example() -> None:
    """Keep the same individuals across the three jobs in §14.5."""
    builder = Builder()
    builder.ruler(4)
    five = builder.reflect("5", builder.b, builder.points["3"])
    nine = builder.reflect("9", builder.b, five)
    builder.reflect("14", builder.points["4"], nine)
    require(builder.costs() == (0, 12, 6, 0), "Example preparation")
    for keep in (True, False):
        line = Handoff((2, 3, 4, 5))
        scale = line.b // builder.points["14"]
        line.fixed = {scale * x for x in builder.fixed.union(builder.points.values())}
        require(set(line.cuts) <= line.fixed, "Example handoff")
        require(line.run() and line.costs() == (176, 238, STOCK, 96), "Example run")
        line.reset(solved=True, keep_witness=keep)
        if keep:
            check_witness(line, 3, (0, 1, 1), valid=True)
        else:
            require(line.count_from_empty(), "Example report")
        totals = tuple(
            x + y for x, y in zip(builder.costs(), line.costs(), strict=True)
        )
        expected = 546 if keep else 831
        require(sum(totals[:3]) == expected, "Example combined work")
        require(totals[2] == len(builder.points) + STOCK, "Example stock")


def main() -> None:
    """Run examples of cheap inputs, fresh checks and retained evidence."""
    check_example()
    for p in (1, 2):
        size = 2**p
        for choices in product(range(1, size + 1), repeat=size):
            check_ruler(p, choices)
    for p in range(3, 8):
        size = 2**p
        check_ruler(p, tuple(range(1, size + 1)))
    for r in range(2, 33):
        check_alternating(r)
        check_flag(r, yes=True)
        check_flag(r, yes=False)
    runs = proposals = 0
    for n in range(2, 7):
        for lengths in product(range(1, 4), repeat=n):
            check_handoff(lengths)
            runs += 1
            proposals += check_proposals(lengths)
    print(
        f"Checked {runs} handoffs, {proposals} proposals and all construction families."
    )


if __name__ == "__main__":
    main()
