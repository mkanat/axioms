"""End-to-end checks for the explicit resolution proof gap."""

from __future__ import annotations

from itertools import combinations, product

from .against_sat import solve
from .analyze_prefix_proofs import close, cover, extract, matching, narrow, project
from .books import Formula
from .check import equal, require
from .families import chain
from .prefix_proofs import Prefix, Proof, row
from .regular_proofs import ENFORCER, LOCAL_ORDER, Regular
from .resolution import encode, replay


def signs() -> Formula:
    """Forbid each of the eight assignments to three variables."""
    return Formula.padded(
        3,
        [tuple(i * x for i, x in enumerate(s, 1)) for s in product((1, -1), repeat=3)],
    )


def solver() -> None:
    """Check both sides of the reduction and the disabled root on small formulas."""
    gadget = Formula.padded(len(LOCAL_ORDER), ENFORCER)
    models = gadget.solutions()
    equal(len(models), 18)
    require(all(not (z & 1) for z in models))
    for f in (chain(2), chain(2, conflict=False)):
        g = Prefix(f, 1, 1)
        h = Regular(g)
        for t in (g, h):
            k = Formula.padded(t.n, t.cnf)
            require(not solve(k, k.free))
        off = Formula.padded(g.n, (c for c in g.cnf if c != (g.nodes[0].active,)))
        require(off.satisfies(0))
        require(solve(off, off.free))
    for f in (signs(), Formula(3, signs().clauses[1:])):
        core = Prefix(f, 2, 1)
        k = Formula.padded(core.n, core.cnf)
        require(not solve(k, k.free))


def check_matching() -> None:
    """Test every nonempty list at three rows over a common four-element range."""
    pool = set(range(3))
    count = 0
    for masks in product(range(1, 16), repeat=3):
        children = {
            i: {j + 3 for j in range(4) if mask & (1 << j)}
            for i, mask in enumerate(masks)
        }
        for old in (set[int](), {0}):
            blocked = cover(children, old)
            rest = pool - old
            exists = all(
                len(set().union(*(children[i] for i in s)) - blocked) >= 2 * len(s)
                for k in range(1, len(rest) + 1)
                for s in combinations(rest, k)
            )
            mate, bad = matching(children, old, pool)
            equal(not bad, exists)
            if exists:
                equal(len(set(mate.values())), 2 * len(rest))
                require(
                    all(
                        mate[(i, b)] in children[i] - blocked
                        for i in rest
                        for b in range(2)
                    )
                )
            closed, assignment = close(children, old, pool)
            require(old <= closed <= pool)
            require(
                len(cover(children, closed)) + 3 * len(old)
                <= len(blocked) + 3 * len(closed)
            )
            equal(len(set(assignment.values())), 2 * len(pool - closed))
            count += 1
    print("Hall and support checks", count)


def extra_lines() -> None:
    """Prepend an unordered implication derivation involving six distinct cells."""
    f = chain(6, conflict=False)
    g = Prefix(f, 3, 1)
    pi = Proof(g.cnf)
    i = 1
    c = ()
    for _ in range(5):
        node = g.nodes[i]
        i = node.children[0]
        d = row((-node.active, -node.lists[0][0][0], g.nodes[i].active))
        c = pi.resolve(c, d, node.active) if c else d
    require(len({g.nodes[g.owner[abs(x)]].cell for x in c}) == f.n)
    g.short(pi, f.solutions()[0])
    replay(pi.cnf, encode(tuple(pi.lines)))
    reduced, fixed = narrow(g, pi, f.n)
    require(any(abs(x) in fixed and fixed[abs(x)] == (x > 0) for x in c))
    replay(reduced.cnf, encode(tuple(reduced.lines)))
    equal(extract(g, reduced, fixed), f.solutions()[0])


def profile(pi: Proof) -> tuple[int, int, int, int]:
    """Compute depth, width and the space of a left-first tree replay."""
    # Reference numbers start at one. Keep both parents while adding their resolvent.
    cost = [(0, 0, 0, 0)]
    for line in pi.lines:
        length = len(line.row)
        if not line.right:
            cost.append((0, length, 1, length))
            continue
        (a, u, p, x), (b, v, q, y) = cost[line.left], cost[line.right]
        keep = len(pi.lines[line.left - 1].row)
        together = keep + len(pi.lines[line.right - 1].row) + length
        cost.append(
            (
                1 + max(a, b),
                max(length, u, v),
                max(p, 1 + q, 3),
                max(x, keep + y, together),
            )
        )
    return cost[-1]


def ordered(g: Prefix, witness: int, *, regular: bool = False) -> None:
    """Use a fixed order and then recover a witness from the serialized proof."""
    if regular:
        h = Regular(g)
        proof = h.short(witness)
        data = proof.verify(h.order)
        print(
            "Regular variables, clauses, lines, bytes",
            h.n,
            len(h.cnf),
            len(proof.lines),
            len(data),
        )
        depth, width, clauses, slots = profile(proof)
        require(clauses <= depth + 2 and slots <= width * clauses)
        print(
            "Depth, width, replay clauses, replay literals",
            depth,
            width,
            clauses,
            slots,
        )
        pi = project(proof, h.private, h.master)
        equal(set(pi.cnf), set(g.cnf))
    else:
        pi = Proof(g.cnf)
        g.short(pi, witness)
    pi.verify(g.order)
    small, fixed = narrow(g, pi, 3)
    small.verify(g.order)
    require(g.source.satisfies(extract(g, small, fixed)))


def switches(*, trees: bool) -> None:
    """Toggle each possible clause while keeping the exact unsigned shape."""
    source = signs()
    full = Regular(Prefix(source, 2, 1, uniform=True, trees=trees))

    def shape(h: Regular) -> list[tuple[int, ...]]:
        return sorted(h.cnf, key=lambda c: tuple(map(abs, c)))

    before = shape(full)
    touched: set[int] = set()
    for i in range(len(source.clauses)):
        f = Formula(3, source.clauses[:i] + source.clauses[i + 1 :])
        g = Prefix(f, 2, 1, uniform=True, trees=trees)
        h = Regular(g)
        equal(full.order, h.order)
        changed = [
            (x, y)
            for a, b in zip(before, shape(h), strict=True)
            for x, y in zip(a, b, strict=True)
            if x != y
        ]
        first, second = changed
        equal(first, (-second[0], -second[1]))
        equal(first[0], -first[1])
        touched.add(abs(first[0]))
        ordered(g, f.solutions()[0], regular=i == 0)
    equal(len(touched), len(source.clauses))
    print("Single-switch comparisons with unchanged incidence and order", len(touched))


def main() -> None:
    """Exercise both directions on explicit inputs, including multiple witnesses."""
    solver()
    check_matching()
    extra_lines()
    switches(trees=False)
    switches(trees=True)
    f = signs()
    trials = 0
    for k in range(len(f.clauses)):
        source = Formula(f.n, f.clauses[:k] + f.clauses[k + 1 :])
        ordered(Prefix(source, 2, 1), source.solutions()[0], regular=k == 0)
        trials += 1
    for n, q, r, expand in [(4, 2, 2, True), (5, 3, 2, False)]:
        source = Formula.padded(n, [(1, 2, -3), (-2, 3, 4), (-4, 1, 2), (-1, 2, n)])
        g = Prefix(source, q, r)
        for j, x in enumerate(source.solutions()):
            ordered(g, x, regular=j == 0 and expand)
            trials += 1
    print("Ordered refutations and extraction checks", trials)


if __name__ == "__main__":
    main()
