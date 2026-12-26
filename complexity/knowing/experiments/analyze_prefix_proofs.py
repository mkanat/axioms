"""Recover a witness from a resolution refutation using only its checked lines."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .check import require
from .prefix_proofs import Proof, row
from .resolution import normalize

if TYPE_CHECKING:
    from .books import Clause
    from .prefix_proofs import Node, Prefix

type Match = dict[tuple[int, int], int]


def project(pi: Proof, fixed: dict[int, bool], names: dict[int, int]) -> Proof:
    """Propagate subclauses through constants and variable identifications."""

    def translated(c: Clause) -> Clause | None:
        kept: set[int] = set()
        for x in c:
            if abs(x) in fixed:
                if fixed[abs(x)] == (x > 0):
                    return None
            else:
                y = names[abs(x)] * (1 if x > 0 else -1)
                if -y in kept:
                    return None
                kept.add(y)
        return row(kept)

    target = normalize(d for c in pi.cnf if (d := translated(c)) is not None)
    out = Proof(target)
    lift: dict[int, Clause] = {}
    for i, line in enumerate(pi.lines, 1):
        d = translated(line.row)
        if d is None:
            continue
        if not line.right:
            out.get(d)
            lift[i] = d
        else:
            for parent in (line.left, line.right):
                if parent in lift and set(lift[parent]).issubset(d):
                    lift[i] = lift[parent]
                    break
            else:
                lift[i] = out.resolve(
                    lift[line.left], lift[line.right], names[line.pivot]
                )
                require(set(lift[i]).issubset(d))
        if not lift[i]:
            return out
    raise ArithmeticError("Projection lost the empty clause")


def requests(g: Prefix, c: Clause, width: int) -> dict[int, int]:
    """Choose one sufficient setting at each of the first width distinct cells."""
    wishes: dict[int, int] = {}
    for x in c:
        i = g.owner[abs(x)]
        if i:
            u = g.nodes[i]
            copy = (i - 1) % 2
            # First bit chooses the active copy. Second bit fills the inactive one.
            option = copy if abs(x) == u.active and x > 0 else 1 - copy
            wishes[u.cell] = option + 2 * int(x > 0)
            if len(wishes) == width:
                return wishes
    return {}


def restrict_cells(g: Prefix, settings: dict[int, int]) -> dict[int, bool]:
    """Fix one copy in each cell, then disable pointers into inactive rows."""
    fixed = {g.nodes[0].active: True, **g.settings}
    for i, u in enumerate(g.nodes[1:]):
        s = settings[u.cell]
        active = i % 2 == s % 2
        if not active:
            fixed.update(dict.fromkeys(u.variables(), bool(s // 2)))
        fixed[u.active] = active
    for u in g.nodes:
        if fixed[u.active] and u.children:
            for choices, _ in u.lists:
                for x, v in zip(choices, u.children, strict=True):
                    if not fixed[g.nodes[v].active]:
                        fixed[x] = False
    return fixed


def narrow(g: Prefix, pi: Proof, width: int) -> tuple[Proof, dict[int, bool]]:
    """Derandomize the union bound by minimizing conditional expectation."""
    pending = [e for line in pi.lines if (e := requests(g, line.row, width))]
    require(len(pending) * 3**width < 4**width)
    settings: dict[int, int] = {}
    for cell in range(1, 1 + len(g.nodes) // 2):
        weights = [0] * 4
        for e in pending:
            if cell in e:
                weights[e[cell]] += 3 ** (len(e) - 1) * 4 ** (width - len(e))
        s = max(range(4), key=weights.__getitem__)
        settings[cell] = s
        pending = [e for e in pending if e.pop(cell, None) != s]
    require(not pending)
    fixed = restrict_cells(g, settings)
    reduced = project(pi, fixed, {x: x for x in g.order})
    require(
        all(
            len({g.nodes[g.owner[abs(x)]].cell for x in line.row} - {0}) < width
            for line in reduced.lines
        )
    )
    return reduced, fixed


def cover(children: dict[int, set[int]], s: set[int]) -> set[int]:
    """Take just one step. Prefixes are stored on all these rows."""
    return s.union(*(children[i] for i in s))


def matching(
    children: dict[int, set[int]], old: set[int], pool: set[int]
) -> tuple[Match, set[int]]:
    """Return either a matching or the deficient set found by an alternating search."""
    blocked = cover(children, old)
    owners: dict[int, tuple[int, int]] = {}
    seen: set[tuple[int, int]] = set()

    def add(pair: tuple[int, int]) -> bool:
        if pair in seen:
            return False
        seen.add(pair)
        for v in sorted(children[pair[0]] - blocked):
            if v not in owners or add(owners[v]):
                owners[v] = pair
                return True
        return False

    for i in sorted(pool - old):
        if children[i]:
            for b in range(2):
                seen.clear()
                if not add((i, b)):
                    bad = {u for u, _ in seen}
                    require(
                        len(set().union(*(children[u] for u in bad)) - blocked)
                        < 2 * len(bad)
                    )
                    return {}, bad
    return {pair: v for v, pair in owners.items()}, set()


def close(
    children: dict[int, set[int]], start: set[int], pool: set[int]
) -> tuple[set[int], Match]:
    """Absorb deficient sets only from the two parent supports."""
    current = start.copy()
    require(current <= pool)
    while True:
        mate, bad = matching(children, current, pool)
        if not bad:
            return current, mate
        require(bad <= pool - current)
        current.update(bad)


@dataclass
class State:
    """Store prefixes on the neighborhood and choices on its generating set."""

    bits: dict[int, int]
    values: dict[int, bool]

    def shrink(
        self, g: Prefix, children: dict[int, set[int]], support: set[int]
    ) -> None:
        """Forget all information outside the chosen parent."""
        self.bits = {i: self.bits[i] for i in cover(children, support)}
        self.values = {
            x: self.values[x] for i in support for x in g.nodes[i].variables()
        }

    def assign(self, u: Node, bits: int, picks: tuple[int, ...]) -> None:
        """Write the Boolean row using canonical flags."""
        self.values[u.active] = True
        for j, pair in enumerate(u.bits):
            for b, x in enumerate(pair):
                self.values[x] = ((bits >> j) & 1) == b
        for k, (choices, flags) in zip(picks, u.lists, strict=True):
            for j, x in enumerate(choices):
                self.values[x] = j == k
            for j, x in enumerate(flags):
                self.values[x] = j < k

    def extend(
        self,
        g: Prefix,
        children: dict[int, set[int]],
        old: set[int],
        pool: set[int],
        mate: Match,
    ) -> int | None:
        """Extend downward by level until a leaf gives a witness."""
        for i in sorted(pool - old):
            u = g.nodes[i]
            bits = self.bits.setdefault(i, 0)
            if u.children:
                picks = []
                for b in range(2):
                    v = mate[(i, b)]
                    require(v not in self.bits)
                    self.bits[v] = bits | (b << u.depth)
                    picks.append(u.children.index(v))
                self.assign(u, bits, tuple(picks))
            else:
                for k, c in enumerate(g.menu):
                    if not g.controls.get(k + 1, True):
                        continue
                    if all(bool(bits & (1 << (abs(x) - 1))) != (x > 0) for x in c):
                        self.assign(u, bits, (k,))
                        break
                else:
                    return bits
        for i in cover(children, pool):
            self.bits.setdefault(i, 0)
        return None


def extract(g: Prefix, pi: Proof, fixed: dict[int, bool]) -> int:
    """Run the forward support computation and a single backward traversal."""
    children = {
        i: {v for v in u.children if fixed[g.nodes[v].active]}
        for i, u in enumerate(g.nodes)
        if fixed[u.active]
    }
    supports: dict[int, set[int]] = {}
    matches: dict[int, Match] = {}
    for i, line in enumerate(pi.lines, 1):
        s = {g.owner[abs(x)] for x in line.row}
        if line.right:
            supports[i], matches[i] = close(
                children, s, supports[line.left] | supports[line.right]
            )
        else:
            supports[i] = s
    i = len(pi.lines)
    require(not supports[i], "The empty line has a nonempty support. Check expansion.")
    state = State({}, {})
    while True:
        line = pi.lines[i - 1]
        require(all(state.values[abs(x)] != (x > 0) for x in line.row))
        require(line.right, "Reached a false input clause.")
        pool = supports[line.left] | supports[line.right]
        result = state.extend(g, children, supports[i], pool, matches[i])
        if result is not None:
            require(g.source.satisfies(result))
            return result
        i = line.right if state.values[line.pivot] else line.left
        state.shrink(g, children, supports[i])
