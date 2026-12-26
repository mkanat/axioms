"""Execute §15.5 with doubled integer coordinates and exact dyadic midpoints."""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from complexity.partition.check_partition import Lengths

if TYPE_CHECKING or __package__:
    from complexity.partition.check_partition import Line, groups, require
else:
    from check_partition import Line, groups, require


STOCK = 11


def divides(lengths: tuple[Fraction, ...]) -> bool:
    """Label a leaf by all attainable sums, also used as an independent oracle."""
    sums = {Fraction(0)}
    for x in lengths:
        sums |= {y + x for y in sums}
    return sum(lengths, Fraction(0)) / 2 in sums


def labels(w: int, d: int) -> dict[int, Fraction]:
    """Compile the fraction at each possible successful leaf for small fields."""
    table: dict[int, Fraction] = {}
    for p in range(1, 1 << w):
        for q in range(1, 1 << d):
            i = (p << (2 * d)) // q
            r = Fraction(p, q)
            require(table.setdefault(i, r) == r, "Two ratios in one cell")
    return table


class Workspace(Line):
    """Keep four temporary roles and the stationary mark at eight."""

    def __init__(self, lengths: Lengths, widths: Lengths) -> None:
        """Clear the constructor's helpers and leave room for exact bisections."""
        scale = 1 << (max(widths) + 2 * min(widths))
        super().__init__(tuple(scale * x for x in lengths))
        self.fixed = set(self.cuts)
        self.setup()
        self.reflect("eight", self.a, self.points["H1"])
        self.sources = {
            "t0": self.a,
            "t1": self.b,
            "t2": self.points["R"],
            "t3": self.points["L"],
        }
        self.free: list[str] = []
        for role in self.sources:
            self.release(role)

    def release(self, role: str) -> None:
        """Return an interior role to its own parking position."""
        if role in self.sources:
            self.reflect(role, self.sources[role], self.points["eight"])
            self.free.append(role)

    def bisect(self, a: str, b: str) -> str:
        """Use a different helper from either operand."""
        role = self.free.pop()
        self.midpoint(role, self.points[a], self.points[b])
        return role

    def copy_piece(self, side: int, i: int) -> None:
        """Place an exterior copy by the two operations of §7.1."""
        a, b = self.cuts[i : i + 2]
        if side < 0:
            a, b = b, a
        h = self.midpoint(f"H{side}", self.points["R" if side > 0 else "L"], b)
        self.reflect(f"Y{side}", a, h)

    def multiple(self, a: str, b: str, p: int, w: int) -> str:
        """Follow the fixed path to a strict interior dyadic multiple."""
        for j in reversed(range(w)):
            mid = self.bisect(a, b)
            if p == 1 << j:
                self.release(a)
                self.release(b)
                return mid
            if p < 1 << j:
                self.release(b)
                b = mid
            else:
                self.release(a)
                a = mid
                p -= 1 << j
        raise ValueError("Multiplier outside the segment")

    def locate(self, w: int, d: int) -> int:
        """Obtain a cell index using only comparisons at A, including ties."""
        x = self.multiple("R", "Y1", 1, w)
        a, b = "L", "Y-1"
        i = 0
        for _ in range(w + 2 * d):
            mid = self.bisect(a, b)
            self.reads += 1
            i *= 2
            if self.points[x] < -self.points[mid]:
                self.release(b)
                b = mid
            else:
                self.release(a)
                a = mid
                i += 1
        for role in (x, a, b):
            self.release(role)
        return i

    def check(self, r: Fraction, w: int) -> bool:
        """Compare q times the piece with p times the reference at one scale."""
        x = self.multiple("R", "Y1", r.denominator, w)
        y = self.multiple("L", "Y-1", r.numerator, w)
        self.reads += 1
        tie = self.points[x] == -self.points[y]
        self.release(x)
        self.release(y)
        return tie

    def exhaustive(self) -> bool:
        """Run exact comparisons with the extra helpers still parked."""
        for tail in product((-1, 1), repeat=len(self.cuts) - 2):
            mask = (1, *tail)
            if -1 in mask and not self.compare(groups(mask, 1), groups(mask, -1)):
                return True
        return False

    def decide(self, widths: Lengths) -> tuple[bool, str]:
        """Read all ratios or dispatch to the exact fallback."""
        d = min(widths)
        j = widths.index(d)
        ratios: list[Fraction] = []
        for i, w in enumerate(widths):
            self.copy_piece(1, i)
            self.copy_piece(-1, j)
            r = labels(w, d).get(self.locate(w, d))
            passed = r is not None and self.check(r, w)
            self.park(1)
            self.park(-1)
            require(set(self.free) == self.sources.keys(), "Leaked a working role")
            if r is None or not passed:
                return self.exhaustive(), "missing" if r is None else "failed"
            ratios.append(r)
        return divides(tuple(ratios)), "fast"


def main() -> None:
    """Exercise every small field contents and lengths beyond the layout."""
    counts = dict.fromkeys(("fast", "missing", "failed"), 0)
    for widths in ((1, 1), (1, 2), (2, 2, 2), (3, 2, 1, 2), (3, 5, 2), (4, 4)):
        for xs in product(*(range(1, max(7, (1 << w) + 2)) for w in widths)):
            line = Workspace(xs, widths)
            answer, path = line.decide(widths)
            counts[path] += 1
            require(
                answer == divides(tuple(map(Fraction, xs))),
                f"Wrong decision {xs} {widths} {path}",
            )
            if all(x < 1 << w for x, w in zip(xs, widths, strict=True)):
                require(path == "fast", "Fallback on a fitting request")
            if path == "fast":
                s = sum(widths)
                reads, imposed, fresh, _ = line.costs()
                require(reads <= 4 * s, "Read budget")
                require(
                    imposed <= 2 * (STOCK + 8 * len(xs) + 12 * s), "Placement budget"
                )
                require(fresh == STOCK, "Stock budget")
    require(all(counts.values()), "Missing a path")
    print(counts)


if __name__ == "__main__":
    main()
