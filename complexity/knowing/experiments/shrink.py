"""Reduce the number of inputs, keeping one copy of the current circuit.

Supply may give completely spurious proposals when a count is wrong.
When the count is exact its list must contain the unique sorted output.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .affine import cover, label
from .saving import Build
from .wrong import Projection, copy_once, xor

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from .affine import Fiber, Group
    from .saving import Program
    from .wrong import Supply


def _map(b: Build, f: Fiber, free: Sequence[int]) -> list[int]:
    """Each output is an affine function of the free bits."""
    k = len(free) + f.rank
    cols = f.coefficients(k)
    source = [*free, 1]
    return [
        xor(b, (x for x, c in zip(source, cols, strict=True) if c >> j & 1))
        for j in range(k)
    ]


@dataclass(frozen=True)
class Menu:
    """Choose a restriction with r-1 bits and supply k-r free bits."""

    k: int
    r: int
    branches: tuple[Fiber, ...]

    def __post_init__(self) -> None:
        """Require a nonempty menu and enough room for the selector."""
        if not 1 <= self.r <= self.k or not 1 <= len(self.branches) <= 1 << (
            self.r - 1
        ):
            raise ValueError("Invalid selector size")
        if any(f.rank != self.r or len(f.columns) > self.k for f in self.branches):
            raise ValueError("A restriction does not fit")

    def generate(self, x: int) -> int:
        """Use branch zero for unused codes."""
        low = self.k - self.r
        slot = x >> low
        f = self.branches[slot] if slot < len(self.branches) else self.branches[0]
        return f.generate(self.k, x % (1 << low))

    def contains(self, y: int) -> bool:
        """Test membership independently of the generator."""
        return any(label(f.columns, y) == f.target for f in self.branches)

    def emit(self, b: Build) -> list[int]:
        """Multiplex the affine maps. Return all k wires."""
        if len(b.x) != self.k - 1:
            raise ValueError("Wrong dimensions")
        free, index = b.x[: self.k - self.r], b.x[self.k - self.r :]
        rows = []
        enabled = []
        for i, f in enumerate(self.branches):
            rows.append(_map(b, f, free))
            enabled.append(
                b.fold(
                    "&", (v if i >> j & 1 else b.neg(v) for j, v in enumerate(index))
                )
            )
        enabled[0] = b.neg(b.fold("|", enabled[1:]))
        return [
            b.fold(
                "|",
                (b.gate("&", z, row[j]) for z, row in zip(enabled, rows, strict=True)),
            )
            for j in range(self.k)
        ]

    def compose(self, p: Program) -> Program:
        """Append just one copy of p to the input map."""
        b = Build(self.k - 1)
        return b.finish(copy_once(b, p, self.emit(b)))


def _checked(p: Program, candidates: Iterator[int] | range) -> int | None:
    return next((x for x in candidates if p.counter(x) & 1), None)


def _proposals(p: Program, j: int, counts: range, supply: Supply) -> Iterator[Group]:
    for a in counts:
        problem = Projection(p, j, a)
        for x in supply(problem):
            if rows := problem.decode(x):
                yield rows


def step(p: Program, r: int, supply: Supply) -> Menu | int | None:
    """Return an assignment, a menu preserving feasibility, or a negative answer."""
    k, size = p.n, 1 << r
    if k == 1:
        return _checked(p, range(2))
    small = _proposals(p, k, range(1, min(size, 1 << k) + 1), supply)
    found = _checked(p, (x for s in small for x in s))
    if found is not None:
        return found
    branches = []
    for j in range(r, k + 1):
        guesses = range(size, min(2 * size, 1 << j) + 1)
        groups = {s[:size] for s in _proposals(p, j, guesses, supply)}
        if len(groups) >= 1 << k:
            return _checked(p, range(1 << k))
        branches.extend(cover(j, r, groups))
    if not branches:
        return None
    return Menu(k, r, tuple(branches))


def search(p: Program, supply: Supply) -> int | None:
    """Use the same threshold throughout. Lift the result through the saved menus."""
    r = 1 + (p.n**2 - 1).bit_length()
    trail = []
    current = p
    while isinstance(result := step(current, r, supply), Menu):
        trail.append(result)
        current = result.compose(current)
    if result is None:
        return None
    for m in reversed(trail):
        result = m.generate(result)
    return result
