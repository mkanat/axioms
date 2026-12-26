"""Execute the four-helper procedure and compare actual GCD costs.

Positions in the harness use half-units. Only questions and named roles
control a run. The harness rejects every collision, including with a helper
that is just about to move. Numerical gcd is used only after a report.
"""

from __future__ import annotations

from argparse import ArgumentParser
from dataclasses import dataclass
from math import gcd
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING or __package__:
    from complexity.gcd.check_construction import Line
else:
    from check_construction import Line

HELPERS = ("H", "J", "K", "L", "M")


class Cost(NamedTuple):
    """Read, imposed decision and creation counts on one run."""

    reads: int
    imposed: int
    created: int

    @property
    def work(self) -> int:
        """Count all actions on this run."""
        return sum(self)


@dataclass
class Drawing:
    """Only named helpers may change. A hybrid can keep a fifth as pivot."""

    pos: dict[str, int]
    anchor: str = "X"
    reads: int = 0
    imposed: int = 0

    def ask(self, center: str, a: str, b: str, scale: int = 1) -> int:
        """Ask one ordinary or half-distance question."""
        if center in {a, b} or a == b or scale not in {1, 2}:
            raise AssertionError((center, a, b, scale))
        self.reads += 1
        x = self.pos[center]
        left = scale * abs(self.pos[a] - x)
        right = abs(self.pos[b] - x)
        return (left > right) - (left < right)

    def place(
        self, a: str, b: str, *keep: str, halve: bool = False, reuse: str | None = None
    ) -> str:
        """Use two ties. Retain the operands and any other live roles."""
        if a == b:
            raise AssertionError(a)
        spare = reuse or next(h for h in HELPERS if h not in {a, b, self.anchor, *keep})
        if spare in {a, b, self.anchor, *keep} or spare not in HELPERS:
            raise AssertionError(spare)
        if halve:
            target, odd = divmod(self.pos[a] + self.pos[b], 2)
            if odd:
                raise AssertionError(self.pos)
        else:
            target = 2 * self.pos[b] - self.pos[a]
        if target in self.pos.values():
            raise AssertionError((self.pos, spare, target))
        self.pos[spare] = target
        self.imposed += 2
        return spare

    def solve(self, threshold: int | None) -> tuple[str, str]:
        """Use fixed-anchor execution at zero and subtraction alone at None.

        At a positive threshold, fold when the same side has stayed
        shorter that many times. Resume ordinary subtraction afterwards.
        """
        u, x, v = "A", "X", "B"
        streak = 0
        while True:
            side = self.ask(x, u, v)
            if not side:
                return u, x
            if side > 0:
                u, v = v, u
                streak = 0
            if threshold == 0:
                return self.compact(u, v)
            if streak == threshold:
                # u was the previous pivot. Its distance to x is the
                # short length and the last read already gave 2*ux < uv.
                self.anchor = u
                remainder = self.fold(x, v, None)
                if remainder is None:
                    return u, x
                x, v = remainder, x
                streak = 0
                continue
            # x remains the common endpoint while this step is performed.
            self.anchor = x
            u, x = x, self.place(u, x, v)
            if threshold is not None:
                streak += 1

    def compact(self, u: str, b: str) -> tuple[str, str]:
        """Keep the current pivot fixed. Never park a helper."""
        half = self.ask(self.anchor, u, b, 2)
        if not half:
            return self.anchor, u
        s = self.place(u, self.anchor, b)
        middle = None
        while True:
            if half > 0:
                # The new midpoint may lie inside the next working interval.
                middle = self.place(self.anchor, b, s, halve=True, reuse=middle)
                d = self.place(s, middle, b)
                s, b = d, s
            else:
                if middle and not self.ask(s, self.anchor, middle):
                    return self.anchor, s
                remainder = self.fold(s, b, middle)
                if remainder is None:
                    return self.anchor, s
                s, b = remainder, s
                middle = None
            half = self.ask(self.anchor, s, b, 2)
            if not half:
                return self.anchor, s

    def fold(self, s: str, b: str, middle: str | None) -> str | None:
        """Return a shorter remainder or signal that s is already the answer."""
        prev = s
        y = self.place(self.anchor, s, b, reuse=middle)
        while True:
            test = self.ask(self.anchor, y, b, 2)
            if not test:
                return None
            if test > 0:
                break
            prev, y = (
                y,
                self.place(self.anchor, y, s, b, reuse=None if prev == s else prev),
            )
        # A fold onto the previous scale would land on an occupied point.
        # The sign also tells which side of the half-scale the result takes.
        sign = self.ask(y, prev, b)
        if not sign:
            return None
        if prev != s and not self.ask(y, s, b):
            return None
        b = self.place(b, y, s, reuse=None if prev == s else prev)
        while True:
            if not self.ask(self.anchor, s, y, 2):
                return self.place(b, s) if sign > 0 else b
            y = self.place(self.anchor, y, s, b, halve=True)
            if sign > 0:
                if not self.ask(y, s, b):
                    return None
                b = self.place(b, y, s)
            sign = self.ask(self.anchor, b, y, 2)
            if not sign:
                return None


def check(p: int, q: int, threshold: int | None = 0) -> Cost:
    """Run a procedure and check its report and protected inputs."""
    if min(p, q) < 1:
        raise ValueError((p, q))
    original = {"A": -2 * p, "X": 0, "B": 2 * q}
    drawing = Drawing(original.copy())
    a, b = drawing.solve(threshold)
    if abs(drawing.pos[a] - drawing.pos[b]) != 2 * gcd(p, q):
        raise AssertionError((p, q, drawing))
    if not original.items() <= drawing.pos.items():
        raise AssertionError(drawing)
    cost = Cost(drawing.reads, drawing.imposed, len(drawing.pos) - 3)
    if cost.created > (5 if threshold else 4):
        raise AssertionError((threshold, cost))
    return cost


def original_cost(p: int, q: int) -> Cost:
    """Measure the original six-helper procedure."""
    line = Line(p, q)
    work = line.verify()
    return Cost(line.reads, work - line.reads - 6, 6)


def costs(p: int, q: int) -> dict[str, Cost]:
    """Run each policy on the same protected input."""
    return {
        "anchored": check(p, q),
        "switch-1": check(p, q, 1),
        "switch-2": check(p, q, 2),
        "switch-3": check(p, q, 3),
        "subtraction": check(p, q, None),
        "original": original_cost(p, q),
    }


def sweep(n: int, *, traces: bool = False) -> None:
    """Measure separate maxima and totals over every reduced input."""
    if n <= 1:
        raise ValueError("Cutoff must be at least 2")
    maxima: dict[str, list[int]] = {}
    totals: dict[str, list[int]] = {}
    count = 0
    for size in range(2, n + 1):
        for p in range(1, size):
            q = size - p
            if gcd(p, q) != 1:
                continue
            count += 1
            if traces:
                fixed, switch = check(p, q), check(p, q, 1)
                print(p, q, fixed.reads, fixed.imposed, switch.reads, switch.imposed)
                continue
            for name, cost in costs(p, q).items():
                high = maxima.setdefault(name, [0] * 4)
                total = totals.setdefault(name, [0] * 4)
                for j, value in enumerate((*cost, cost.work)):
                    high[j] = max(high[j], value)
                    total[j] += value
    if traces:
        return
    print(f"{count} ordered reduced pairs through {n}")
    print("policy       max R F C W    totals R F C W    mean W")
    for name, values in maxima.items():
        print(
            f"{name:12}",
            *values,
            "  ",
            *totals[name],
            "  ",
            f"{totals[name][3] / count:.2f}",
        )


def self_test() -> None:
    """Check both orders, common factors and large exact or near doublings."""
    for left in range(1, 129):
        for right in range(1, 129):
            costs(left, right)
    for k in range(2, 129):
        power = 2**k
        if check(1, power) != Cost(k + 1, 2 * k, min(3, k)):
            raise AssertionError(k)
        for offset in (-1, 0, 1):
            for limit in (0, 1, 2, 3):
                check(1, power + offset, limit)
                check(power + offset, power, limit)
    if check(34, 21, 1) != Cost(8, 14, 4) or check(22, 199) != Cost(30, 42, 4):
        raise AssertionError("Unexpected action counts")
    print("Checked 128 by 128 pairs and inputs near powers of two through 2^128.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", nargs=2, type=int, metavar=("P", "Q"))
    mode.add_argument("--sweep", type=int, metavar="N")
    mode.add_argument("--traces", type=int, metavar="N")
    args = parser.parse_args()
    if args.run:
        for label, result in costs(*args.run).items():
            print(f"{label:12} {result} work={result.work}")
    elif args.sweep is not None:
        sweep(args.sweep)
    elif args.traces is not None:
        sweep(args.traces, traces=True)
    else:
        self_test()
