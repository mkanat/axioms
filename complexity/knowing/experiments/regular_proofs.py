"""Convert a width-three formula to three distinct variables per clause, twice per sign."""

from __future__ import annotations

from collections import Counter
from itertools import chain, pairwise, product
from typing import TYPE_CHECKING

from .check import equal, require
from .prefix_proofs import Proof, row
from .resolution import normalize

if TYPE_CHECKING:
    from .books import Clause
    from .prefix_proofs import Prefix

# Zhang, Peitl and Szeider, arXiv:2405.16149, Appendix A.1, E_(3,2,2).
ENFORCER = (
    (-1, -4, -8),
    (-2, -6, -8),
    (-1, -6, 8),
    (-4, -7, 8),
    (-3, -5, 7),
    (-2, 5, 6),
    (-3, 4, -7),
    (3, -5, 6),
    (2, 5, 7),
    (2, 3, 4),
)
LOCAL_ORDER = (2, 3, 5, 7, 4, 6, 8, 1)
WIDTH = 3
OCCURRENCES = 2


def shifted(offset: int, x: int) -> int:
    """Rename the private variables of a copy of the enforcer."""
    return x + offset if x > 0 else x - offset


def force(proof: Proof, offset: int) -> None:
    """Derive the unit by ordered elimination of the other seven variables."""
    live = {row(shifted(offset, x) for x in c) for c in ENFORCER}
    for i in LOCAL_ORDER[:-1]:
        x = i + offset
        left = (c for c in sorted(live) if x in c)
        right = (c for c in sorted(live) if -x in c)
        new = {c for c in live if x not in c and -x not in c}
        for a, b in product(left, right):
            if all(-j not in a or j == -x for j in b):
                new.add(proof.resolve(a, b, x))
        live = new
    equal(live, {(-offset - 1,)})


def deficits(n: int, rows: list[Clause]) -> list[int]:
    """Count missing signed occurrences after padding."""
    counts = Counter(chain.from_iterable(rows))
    require(max(counts.values()) <= OCCURRENCES)
    return [
        x
        for i in range(1, n + 1)
        for x in (i, -i)
        for _ in range(OCCURRENCES - counts[x])
    ]


class Regular:
    """Remember the master substitution and a model for all private clauses."""

    def fresh(self) -> int:
        """Allocate a single variable."""
        self.n += 1
        return self.n

    def __init__(self, g: Prefix) -> None:
        """Split occurrences, pad clauses, then fill the deficits."""
        self.g = g
        self.n = g.n
        self.master: dict[int, int] = {i: i for i in g.order}
        self.signs: dict[int, list[int]] = {s: [] for x in g.order for s in (x, -x)}
        self.copies: list[Clause] = []
        self.private: dict[int, bool] = {}
        for c in g.cnf:
            copy: list[int] = []
            for x in c:
                v = self.fresh()
                self.master[v] = abs(x)
                self.signs[x].append(v)
                copy.append(v if x > 0 else -v)
            self.copies.append(tuple(copy))
        rows: list[Clause] = []
        self.padded: list[tuple[Clause, Clause]] = []
        priority: list[int] = []
        base = self.copies.copy()
        for x in g.order:
            neg, pos = self.signs[-x], self.signs[x]
            require(neg or pos)
            # A switch is either the first positive copy or the only negative
            # one. In both cases eliminate it after all the guard copies.
            priority.extend(reversed(pos))
            priority.extend(neg)
            base.extend(row((-a, b)) for a, b in pairwise([x, *neg, *pos, x]))
        ports: list[int] = []
        for c in base:
            full = list(c)
            while len(full) < WIDTH:
                offset = self.n
                self.n += len(LOCAL_ORDER)
                full.append(offset + 1)
                rows.extend(tuple(shifted(offset, x) for x in t) for t in ENFORCER)
                ports.extend(offset + i for i in LOCAL_ORDER)
                self.private.update({offset + i: i in {4, 7, 8} for i in LOCAL_ORDER})
            d = row(full)
            self.padded.append((c, d))
            rows.append(d)
        self.fill(rows)
        self.cnf = normalize(rows)
        equal(len(self.cnf), len(rows))
        require(all(len(c) == WIDTH for c in self.cnf))
        equal(deficits(self.n, rows), [])
        rest = sorted(self.private.keys() - set(ports))
        self.order = (*ports, *priority, *g.order, *rest)

    def fill(self, rows: list[Clause]) -> None:
        """Finish the literal counts with clauses having a common private model."""
        missing = deficits(self.n, rows)
        if len(missing) == 1:
            v = self.fresh()
            self.private[v] = True
            missing.extend((v, v, -v, -v))
        ys = [self.fresh() for _ in missing]
        zs = [self.fresh() for _ in missing]
        for i, c in enumerate(missing):
            j = (i + 1) % len(missing)
            rows.extend(
                [(c, ys[i], -zs[i]), (ys[i], -ys[j], -zs[i]), (zs[i], zs[j], -ys[i])]
            )
            self.private[ys[i]] = self.private[zs[i]] = True

    def short(self, witness: int) -> Proof:
        """Derive the master clauses and then use the original ordered derivation."""
        proof = Proof(self.cnf)
        for c, full in self.padded:
            d = full
            for port in full[len(c) :]:
                force(proof, port - 1)
                d = proof.resolve(d, (-port,), port)
            equal(c, d)
        for x in self.g.order:
            for sign, clones in (
                (x, self.signs[-x]),
                (-x, list(reversed(self.signs[x]))),
            ):
                prev = sign
                for v in clones:
                    z = v if sign > 0 else -v
                    if prev != sign:
                        proof.resolve(row((-sign, prev)), row((-prev, z)), prev)
                    prev = z
        rank = {x: i for i, x in enumerate(self.order)}
        for copy, c in zip(self.copies, self.g.cnf, strict=True):
            d = copy
            for v, x in sorted(
                zip(copy, c, strict=True), key=lambda pair: rank[abs(pair[0])]
            ):
                d = proof.resolve(d, row((-v, x)), v)
            equal(d, c)
        self.g.short(proof, witness)
        return proof
