"""One line between two budgets on a fixed acyclic Horn 3-CNF.

Only the initial positive input units encode the three-slot formula.
No algorithm for computing a shortest proof is used by the writer.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import TYPE_CHECKING

from .books import SLOTS
from .resolution import Line, encode, normalize, replay

if TYPE_CHECKING:
    from .books import Clause, Formula
    from .resolution import CNF


def choice(literal: int) -> int:
    """Use the positive unit names 2i-1 and 2i for variable i."""
    return 2 * abs(literal) - int(literal < 0)


@dataclass(frozen=True)
class Port:
    """A possible way to obtain one leaf of the binary tree."""

    source: int
    key: int
    tag: int

    @property
    def row(self) -> Clause:
        """The order of variable names is source, tag, key."""
        return (-self.source, self.tag, -self.key)


@dataclass(frozen=True)
class Task:
    """A fixed formula and a choice of key units to put in a proof prefix."""

    u: int
    tree: tuple[Clause, ...]
    ports: tuple[tuple[Port, ...], ...]
    active: frozenset[int]

    @property
    def budget(self) -> int:
        """Count new input and resolution lines after the supplied prefix."""
        return 5 * len(self.tree) + 2 * self.u - 1

    @property
    def clauses(self) -> CNF:
        """The input set depends only on the dimensions, never on the signs."""
        return normalize(
            [
                *self.tree,
                *((i,) for i in range(1, 2 * self.u + 1)),
                *(p.row for group in self.ports for p in group),
                *((p.key,) for group in self.ports for p in group),
            ]
        )

    def minimum(self) -> int:
        """Minimize the cover cost by trying all nonempty subsets of each pair."""
        return self.budget + min(
            self._penalty(mask) for mask in product((1, 2, 3), repeat=self.u)
        )

    def _penalty(self, mask: tuple[int, ...]) -> int:
        chosen = {
            2 * i + b + 1
            for i, pair in enumerate(mask)
            for b in range(2)
            if pair & (1 << b)
        }
        missing = sum(
            not any(p.source in chosen and p.key in self.active for p in group)
            for group in self.ports
        )
        return 2 * (len(chosen) - self.u) + missing

    def write(self, bits: int | None = None) -> tuple[bytes, bytes]:
        """Return the prefix and a complete proof.

        No assignment means use the guaranteed extra line. A supplied bit mask
        must satisfy the encoded instance. This mode never prints the extra key.
        """
        f = self.clauses
        indices = {c: i for i, c in enumerate(f, 1)}
        lines: list[Line] = []

        def read(c: Clause) -> int:
            lines.append(Line(indices[c], 0, 0, c))
            return len(lines)

        def cut(left: int, right: int, x: int) -> int:
            a = set(lines[left - 1].row)
            b = set(lines[right - 1].row)
            a.remove(x)
            b.remove(-x)
            result = tuple(sorted(a | b, key=abs))
            lines.append(Line(left, right, x, result))
            return len(lines)

        keys = {i: read((i,)) for i in sorted(self.active)}
        prefix = encode(tuple(lines))
        mask = (1 << self.u) - 1 if bits is None else bits
        if not 0 <= mask < 1 << self.u or (bits is not None and mask >> (self.u - 1)):
            raise ValueError("Invalid assignment")
        units = {
            name: read((name,))
            for name in (2 * i + 1 + ((mask >> i) & 1) for i in range(self.u))
        }
        last = read(self.tree[0])
        for row in self.tree[1:]:
            last = cut(read(row), last, row[0])
        for group in self.ports:
            allowed = [p for p in group if p.source in units]
            # The switch is the last option on each clause tag. Picking it
            # makes the fallback suffix identical for every prefix of this shape.
            port = (
                allowed[-1]
                if bits is None
                else next((p for p in allowed if p.key in keys), allowed[0])
            )
            if port.key not in keys:
                if bits is not None:
                    raise ValueError("Assignment misses a tag")
                keys[port.key] = read((port.key,))
            rule = cut(keys[port.key], read(port.row), port.key)
            last = cut(rule, last, port.tag)
        for name, line in units.items():
            last = cut(line, last, name)

        proof = encode(tuple(lines))
        replay(f, proof)
        if last != len(self.active) + self.budget + int(bits is None):
            raise ArithmeticError("Unexpected suffix length")
        return prefix, proof


def instance(f: Formula) -> Task:
    """Compile a three-slot formula to a positive prefix on a fixed Horn instance."""
    u = f.n + 1
    t = u + len(f.clauses) + 1
    offset = 2 * u
    # The complete binary heap has internal vertices 1,...,t-1 and leaves t,...,2t-1.
    tree: tuple[Clause, ...] = (
        (-offset - 1,),
        *((offset + i, -offset - 2 * i, -offset - 2 * i - 1) for i in range(1, t)),
    )
    groups: list[tuple[Port, ...]] = []
    active: set[int] = set()
    key = offset + 2 * t

    def group(options: list[tuple[int, bool]]) -> None:
        nonlocal key
        tag = offset + t + len(groups)
        ports: list[Port] = []
        for source, enabled in options:
            ports.append(Port(source, key, tag))
            if enabled:
                active.add(key)
            key += 1
        groups.append(tuple(ports))

    for i in range(1, u + 1):
        group([(choice(i), True), (choice(-i), True)])
    for c in f.clauses:
        group(
            [
                (p, choice(c[j]) == p)
                for j in range(SLOTS)
                for p in range(1, 2 * f.n + 1)
            ]
            + [(choice(u), True)]
        )
    group([(choice(-u), True), (choice(u), False)])
    return Task(u, tree, tuple(groups), frozenset(active))
