"""Exercise the three-stage constructions and handoffs of §§13-15."""

from __future__ import annotations

from itertools import accumulate, pairwise, product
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
    )
    from complexity.partition.check_uniform import CARRY, MAIN, STOCK, Counter
else:
    from check_partition import Line, groups, require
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


def check_pairs(p: int, choices: tuple[int, ...]) -> None:
    """Build §13.5 and check a balancing share in every adjacent gap."""
    m = 2**p
    g = 4 * m
    line = Builder()
    line.ruler(2 * g - 2)
    prev, y = 2 * (g - 2), 2 * (2 * g - 2)
    for j, x in enumerate(choices):
        inner = line.add_length(y, 4 * x)
        prev, y = y, line.reflect(f"end{j}", prev, y)
        require(y - prev == 2 * g and prev < inner < y, "Pair boundary")
    end = line.reflect("B", 2 * (2 * g - 6), y)
    require(end == 4 * (g + m * g + 1) and (end // 4) % 2 == 1, "Odd half")
    reads, imposed, fresh, _ = line.costs()
    require(reads == 0 and imposed + fresh <= 33 * m - 6, "Pair construction")
    for a in range(1, m):
        extra = sum(2**i for i in range(1, p + 2) if (a + 1) & (1 << (i - 1)))
        require(g + m * g - (2 * a + 1) + extra == end // 4, "Intervening split")


class Precision(Line):
    """Execute the short branch of §13.6, using only the original cuts."""

    STOCK = 16 + 3 + 2

    def prepare(self) -> None:
        """Guard each fixed role with the paid group scan."""
        self.fixed = set(self.cuts)
        b = self.b
        two = self.reflect("2", 0, b)
        four = self.reflect("4", 0, two)
        eight = self.reflect("8", 0, four)
        q = self.reflect("Q", eight, 0)
        for i in range(1, len(self.cuts)):
            ahead = [abs(x - eight) < abs(x - q) for x in self.cuts[1:-1]]
            self.reads += len(ahead)
            if not any(ahead):
                require(i == len(self.cuts) - 1, "Scan stopped early")
                break
            q = self.reflect("Q", eight, self.cuts[i])
        self.reflect("Q", eight, 0)
        three = self.reflect("3", b, two)
        neg2 = self.reflect("-2", two, 0)
        neg3 = self.reflect("-3", three, 0)
        sixteen = self.reflect("16", 0, eight)
        self.reflect("18", neg2, eight)
        nineteen = self.reflect("19", neg3, eight)
        neg6 = self.reflect("-6", eight, b)
        neg7 = self.reflect("-7", b, neg3)
        neg12 = self.reflect("-12", sixteen, two)
        neg13 = self.reflect("-13", nineteen, three)
        self.midpoint("low", neg6, neg7)
        self.midpoint("high", neg12, neg13)

    def prefix(self, x: int, steps: int) -> int:
        """Reassemble the path label externally to check the interval."""
        neg = self.reflect("negative", x, 0)
        y = self.reflect("Y", neg, self.points["3"])
        label = 0
        for j in range(steps):
            high = j % 2
            mark = self.points["high" if high else "low"]
            self.reads += 1
            choice = int(abs(y) >= abs(mark))
            label = 2 * label + choice
            operand = self.points[str(18 + choice)] if high else choice * self.b
            y = self.reflect("Y" if high else "Z", operand, y)
            self.reflect(
                "Z" if high else "Y", self.points[str(2 + high)], self.points["-6"]
            )
            require(
                y == (6 if high else 12) * self.b + 2 ** (j + 1) * x - label * self.b,
                "Residual",
            )
        self.reflect("Z", self.points["3"], self.points["-6"])
        require(label * self.b <= 2**steps * x < (label + 1) * self.b, "Bad interval")
        return label

    def exact(self, mask: Mask) -> bool:
        """Use the existing base and park both changed individuals."""
        base = self.points["2"]
        total = base
        for i, j in groups(mask, 1):
            h = self.midpoint("H", total, self.cuts[j])
            total = self.reflect("sum", self.cuts[i], h)
        self.reads += 1
        tie = 2 * abs(total - base) == abs(base - self.b)
        self.reflect("H", self.points["2"], self.points["-7"])
        self.reflect("sum", self.points["3"], self.points["-7"])
        return tie


def check_precision(lengths: Lengths, budget: int) -> int:
    """Use all masks in the external test to check the fixed continuation."""
    line = Precision(lengths)
    line.prepare()
    n = len(lengths)
    steps = 4 * budget + 5
    scale = 2**steps
    labels = [0, *(line.prefix(x, steps) for x in line.cuts[1:-1]), scale]
    require(line.reads == (n - 1) * (n + steps), "Scan and precision reads")
    masks = [(*bits, 0) for bits in product((0, 1), repeat=n - 1) if any(bits)]
    possible = []
    answers = []
    for mask in masks:
        selected = [i for i, bit in enumerate(mask) if bit]
        diff = 2 * sum(lengths[i] for i in selected) - sum(lengths)
        estimate = 2 * sum(labels[i + 1] - labels[i] for i in selected) - scale
        if diff == 0:
            answers.append(mask)
        if abs(estimate) <= 2 * n:
            possible.append(mask)
    require(set(answers) <= set(possible), "Lost a solution")
    if sum(lengths) <= 3**budget and n <= budget + 1:
        require(possible == answers, "A false proposal survived the precision bound")
    checks = 0
    if possible:
        for mask in [possible[0], *(x for x in masks if x != possible[0])]:
            checks += 1
            balanced = line.exact(mask)
            require(balanced == (mask in answers), "Wrong verdict")
            if balanced:
                break
        else:
            require(not answers, "Fallback missed a solution")
    m = n - 1
    placements = 17 + m * (2 * steps + 4) + checks * (2 * ((m + 1) // 2) + 2)
    require(line.reads == m * (n + steps) + checks, "Read count")
    require(line.decisions <= 2 * placements, "Imposed decisions")
    require(len(line.points) <= Precision.STOCK, "Stock cap")
    return checks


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


def repeated_input(flags: tuple[bool, ...]) -> tuple[Builder, list[int]]:
    """Read the request and build the §15.4 cuts without moving any flags."""
    m = len(flags)
    unit = 4 * (m + 1)
    line = Builder()
    request = [unit - i if bit else i for i, bit in enumerate(flags, 1)]
    line.fixed = {0, unit, *request}
    line.b = unit
    choices = [unit - y < y for y in request]
    line.reads += m
    require(choices == list(flags), "Misread request")
    evens = [0, line.reflect("first", 0, unit)]
    for j in range(2 * m):
        evens.append(line.reflect(f"even{j}", evens[-2], evens[-1]))
    cuts = evens[:2]
    for j, shift in enumerate(choices):
        middle, right = evens[2 * j + 2 : 2 * j + 4]
        if shift:
            middle = line.midpoint(f"short{j}", cuts[-1], middle)
        cuts.extend((middle, right))
    cuts.append(line.reflect("last", evens[1], cuts[-1]))
    fresh = 2 * m + 2 + sum(choices)
    require(line.costs() == (m, 2 * fresh, fresh, 0), "Construction bill")
    return line, cuts


def check_repeated(flags: tuple[bool, ...]) -> None:
    """Compare both readers against all attainable sums of actual lengths."""
    line, cuts = repeated_input(flags)
    possible = {0}
    for lo, hi in pairwise(cuts):
        require(lo < hi, "Unordered cuts")
        possible |= {v + hi - lo for v in possible}
    answer = cuts[-1] // 2 in possible
    require(answer == any(flags), "Partition on pairs")
    bare = any(
        cuts[i] - cuts[i - 1] != cuts[i + 1] - cuts[i]
        for i in range(2, len(cuts) - 1, 2)
    )
    require(bare == answer, "Fresh reader")
    reads, imposed, fresh, updates = line.costs()
    tag = line.reflect("tag", 0 if any(flags) else cuts[1], cuts[-1])
    require(line.costs() == (reads, imposed + 2, fresh + 1, updates), "Marker bill")
    require((2 * cuts[-1] == tag) == answer, "Half-distance reader")
    if not answer:
        for j in range(len(flags)):
            shifted = tuple(i == j for i in range(len(flags)))
            _, alt = repeated_input(shifted)
            require(
                [
                    i
                    for i, pair in enumerate(zip(cuts, alt, strict=True))
                    if pair[0] != pair[1]
                ]
                == [2 * j + 2],
                "A single flip must move exactly its own middle cut",
            )
            require(tag > alt[-1] and tag != 2 * alt[-1], "Substituted no mark")


def main() -> None:
    """Run examples of cheap inputs, fresh checks and retained evidence."""
    check_example()
    for m in range(1, 9):
        for flags in product((False, True), repeat=m):
            check_repeated(flags)
    check_repeated((False,) * 100)
    check_repeated((True,) * 100)
    for p in (1, 2):
        size = 2**p
        for choices in product(range(1, size + 1), repeat=size):
            check_ruler(p, choices)
            check_pairs(p, choices)
    for p in range(3, 8):
        size = 2**p
        check_ruler(p, tuple(range(1, size + 1)))
        check_pairs(p, tuple(range(1, size + 1)))
    for r in range(2, 33):
        check_alternating(r)
        check_flag(r, yes=True)
        check_flag(r, yes=False)
    require(check_precision((1, 2**25, 2**25), 3) > 1, "Expected exact fallback")
    runs = proposals = 0
    for n in range(2, 7):
        for lengths in product(range(1, 4), repeat=n):
            check_handoff(lengths)
            require(check_precision(lengths, n + 1) <= 1, "Unexpected fallback")
            runs += 1
            proposals += check_proposals(lengths)
    print(
        f"Checked {runs} handoffs, {proposals} proposals and all construction families."
    )


if __name__ == "__main__":
    main()
