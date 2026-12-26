"""Supply an ordered width-four proof covering every input, with repeated leaves counted."""

from __future__ import annotations

from collections import Counter
from itertools import chain, pairwise
from typing import TYPE_CHECKING, override

from .check import equal, require
from .prefix_proofs import row
from .regular_proofs import ENFORCER, shifted
from .resolution import Line, encode, replay

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Clause
    from .resolution import CNF

TRIPLE = 3
GROUP = 4
MIN_ARM = 2
PER_SIGN = 2
PORT_ORDER = (3, 5, 8, 4, 6, 2, 7, 1)
# Ordered derivation on the ten clauses of ENFORCER. The two zero-based
# parent numbers refer to those clauses followed by the derived lines.
PORT_STEPS = (
    (3, 7, 4),
    (3, 7, 6),
    (3, 9, 4),
    (3, 9, 6),
    (5, 5, 10),
    (5, 5, 11),
    (5, 8, 10),
    (5, 8, 12),
    (8, 2, 0),
    (8, 2, 1),
    (8, 3, 0),
    (4, 13, 20),
    (4, 15, 20),
    (4, 17, 18),
    (6, 14, 19),
    (6, 16, 23),
    (6, 22, 19),
    (2, 21, 26),
    (2, 25, 24),
    (7, 28, 27),
)


class Tape:
    """Print the actual tree. Each use of an old premise requires another copy."""

    def __init__(self, cnf: CNF, order: tuple[int, ...]) -> None:
        """Check all triples and the pivot order independently of the encoder."""
        self.cnf = cnf
        self.rank = {x: i for i, x in enumerate(order)}
        self.lines: list[Line] = []
        equal(sorted(order), list(range(1, len(order) + 1)))
        equal(len(cnf), len(set(cnf)))
        require(all(len(c) == TRIPLE and row(c) == c for c in cnf))

    def read(self, i: int) -> int:
        """Copy the input at zero-based position i. Lines are numbered from one."""
        self.lines.append(Line(i + 1, 0, 0, self.cnf[i]))
        return len(self.lines)

    def resolve(self, left: int, right: int, pivot: int) -> int:
        """Accept a signed pivot on the left, and check the produced proof later."""
        a, b = (self.lines[i - 1].row for i in (left, right))
        require(pivot in a and -pivot in b)
        c = row(x for x in (*a, *b) if abs(x) != abs(pivot))
        if pivot < 0:
            left, right = right, left
        self.lines.append(Line(left, right, abs(pivot), c))
        return len(self.lines)

    def check(self, uses: int, *, all_inputs: bool = True) -> tuple[int, int, int]:
        """Replay the byte stream. The empty root alone has no consumer."""
        data = encode(tuple(self.lines))
        proof = replay(self.cnf, data)
        require(proof.width <= GROUP)
        parents: list[int] = []
        counts: Counter[int] = Counter()
        for step in proof.lines:
            if step.right:
                for i in (step.left, step.right):
                    parents.append(i)
                    c = proof.lines[i - 1].row
                    equal(self.rank[step.pivot], min(self.rank[abs(x)] for x in c))
            else:
                counts[step.left] += 1
        equal(sorted(parents), list(range(1, len(proof.lines))))
        if all_inputs:
            equal(sorted(counts), list(range(1, len(self.cnf) + 1)))
        require(max(counts.values()) <= uses)
        return len(proof.lines), len(data), max(counts.values())


class Arms:
    """Keep each data clause. Its three complementary guards force one link."""

    def __init__(self, data: CNF, order: tuple[int, ...]) -> None:
        """Join two opposite implication chains through a single variable."""
        self.data = data
        self.m = len(data)
        self.h = self.m // 2
        self.n = len(order) + self.m - 1
        self.y = self.n
        self.order = (*order, *range(len(order) + 1, self.n + 1))
        require(self.h >= MIN_ARM and self.m == 2 * self.h)
        require(all(len(c) == TRIPLE for c in data))
        u = len(order)
        a = (self.y, *range(u + 1, u + self.h), -self.y)
        b = (-self.y, *range(u + self.h, self.y), self.y)
        self.links = (*pairwise(a), *pairwise(b))
        self.cnf = tuple(self.groups())
        counts = Counter(chain.from_iterable(self.cnf))
        for x in order:
            equal(counts[x], GROUP)
        for x in self.order:
            equal(counts[x], counts[-x])

    def groups(self) -> Iterable[Clause]:
        """Keep slot order fixed even when the user switches a data sign."""
        for c, (a, b) in zip(self.data, self.links, strict=True):
            yield row(c)
            for x in c:
                yield row((-x, -a, b))

    def recover(self, tape: Tape, i: int) -> int:
        """Supply raw clause i before resolving its data literals."""
        equal(tape.cnf[i], self.cnf[i])
        return tape.read(i)

    def print_proof(self, tape: Tape) -> None:
        """Resolve each group first, followed by each arm, then their shared pivot."""
        blocks: list[int] = []
        for i, c in enumerate(self.data):
            link = self.recover(tape, i * GROUP)
            for x in sorted(c, key=lambda x: tape.rank[abs(x)]):
                guard = self.recover(tape, i * GROUP + 1 + c.index(x))
                link = tape.resolve(link, guard, x)
            a, b = self.links[i]
            equal(tape.lines[link - 1].row, row((-a, b)))
            blocks.append(link)
        ends: list[int] = []
        for start in (0, self.h):
            unit = blocks[start]
            for j in range(start + 1, start + self.h):
                unit = tape.resolve(unit, blocks[j], self.links[j][0])
            ends.append(unit)
        tape.resolve(ends[0], ends[1], -self.y)

    def assign(self, bits: int, skip: int) -> dict[int, bool]:
        """Satisfy all the link requirements except link skip."""
        values = {x: bool(bits & (1 << (x - 1))) for x in self.order}
        values[self.y] = skip < self.h
        for i, (_, b) in enumerate(self.links):
            if abs(b) != self.y:
                values[b] = i // self.h == skip // self.h and i < skip
        equal(
            [
                i
                for i, (a, b) in enumerate(self.links)
                if values[abs(a)] == (a > 0) and values[abs(b)] != (b > 0)
            ],
            [skip],
        )
        return values


class Copies(Arms):
    """Replace each variable by one copy per positive-negative pair, with no filler."""

    def __init__(self, data: CNF, order: tuple[int, ...]) -> None:
        """Pair the two free port occurrences with successive implication clauses."""
        super().__init__(data, order)
        self.base = self.cnf
        counts = Counter(chain.from_iterable(self.base))
        cycles: dict[int, tuple[int, ...]] = {}
        self.location: dict[int, tuple[int, int]] = {}
        self.edges: dict[tuple[int, int], int] = {}
        extra: list[int] = []
        for x in self.order:
            more = tuple(range(self.n + 1, self.n + counts[x]))
            extra.extend(more)
            self.n += len(more)
            cycles[x] = (x, *more)
            for j, copy in enumerate(cycles[x]):
                self.location[copy] = (x, j)
        self.cycles = cycles
        used: Counter[int] = Counter()
        rows: list[Clause] = []
        for c in self.base:
            mapped: list[int] = []
            for x in c:
                v = cycles[abs(x)][used[x]]
                used[x] += 1
                mapped.append(v if x > 0 else -v)
            rows.append(row(mapped))
        equal(self.n, 6 * self.m)
        self.offset = self.n
        for x, cycle in cycles.items():
            for j, v in enumerate(cycle):
                port = self.offset + (len(self.edges) // 2) * len(PORT_ORDER) + 1
                self.edges[(x, j)] = len(rows)
                rows.append(row((-v, cycle[(j + 1) % len(cycle)], port)))
        self.port_start = len(rows)
        ports: list[int] = []
        for _ in range(len(self.edges) // 2):
            rows.extend(row(shifted(self.n, x) for x in c) for c in ENFORCER)
            ports.extend(self.n + j for j in PORT_ORDER)
            self.n += len(PORT_ORDER)
        self.order = (*ports, *extra, *self.order)
        self.cnf = tuple(rows)
        equal(self.n, 30 * self.m)
        equal(len(rows), 40 * self.m)
        occ = Counter(chain.from_iterable(rows))
        require(all(occ[x] == occ[-x] == PER_SIGN for x in self.order))

    def prove_port(self, tape: Tape, i: int, k: int) -> int:
        """Unroll the tree of the Lean certificate, printing repeated inputs anew."""
        if k < len(ENFORCER):
            return tape.read(self.port_start + i * len(ENFORCER) + k)
        x, left, right = PORT_STEPS[k - len(ENFORCER)]
        return tape.resolve(
            self.prove_port(tape, i, left),
            self.prove_port(tape, i, right),
            self.offset + i * len(PORT_ORDER) + x,
        )

    def implication(self, tape: Tape, x: int, j: int) -> int:
        """Recover one directed edge including the entire unit proof of the port."""
        i = self.edges[(x, j)]
        port = self.cnf[i][-1]
        p = (port - self.offset - 1) // len(PORT_ORDER)
        z = self.prove_port(tape, p, len(ENFORCER) + len(PORT_STEPS) - 1)
        equal(tape.lines[z - 1].row, (-port,))
        return tape.resolve(tape.read(i), z, port)

    @override
    def recover(self, tape: Tape, i: int) -> int:
        """Visit each occurrence in pivot order and reduce it to copy zero."""
        line = tape.read(i)
        for lit in sorted(self.cnf[i], key=lambda val: tape.rank[abs(val)]):
            x, j = self.location[abs(lit)]
            if not j:
                continue
            if lit > 0:
                for k in range(j, len(self.cycles[x])):
                    line = tape.resolve(
                        line, self.implication(tape, x, k), self.cycles[x][k]
                    )
            else:
                prev = self.implication(tape, x, 0)
                for k in range(1, j):
                    prev = tape.resolve(
                        prev, self.implication(tape, x, k), self.cycles[x][k]
                    )
                line = tape.resolve(line, prev, lit)
        equal(tape.lines[line - 1].row, self.base[i])
        return line

    @override
    def assign(self, bits: int, skip: int) -> dict[int, bool]:
        """Lift the constant assignment on copies and the fixed enforcer model."""
        raw = super().assign(bits, skip)
        values = {copy: raw[x] for copy, (x, _) in self.location.items()}
        for i in range(self.offset, self.n, len(PORT_ORDER)):
            values.update({i + j: j in {4, 7, 8} for j in PORT_ORDER})
        return values
