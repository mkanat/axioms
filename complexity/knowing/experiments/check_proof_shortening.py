"""Check the proof with every input, the marked clause sets and the query counts."""

from __future__ import annotations

from itertools import combinations, product
from typing import TYPE_CHECKING

from .against_sat import solve
from .books import Formula
from .check import equal, require
from .counterexample_rows import LocalExamples
from .prefix_proofs import row
from .regular_proofs import ENFORCER, shifted
from .route_codes import SIZE, Code
from .route_formula import holds
from .route_network import END, Network
from .shown_proof import GROUP, PORT_ORDER, PORT_STEPS, Arms, Copies, Tape

if TYPE_CHECKING:
    from collections.abc import Collection

    from .books import Clause
    from .resolution import CNF

PORT_LENGTH = len(ENFORCER) + len(PORT_STEPS)
MAX_REPEATS = 30


def sat(rows: Collection[Clause]) -> bool:
    """Renumber just the variables in the selected clauses for independent replay."""
    names = {x: j for j, x in enumerate(sorted({abs(x) for c in rows for x in c}), 1)}
    f = Formula.padded(
        len(names),
        (tuple(names[abs(x)] if x > 0 else -names[-x] for x in c) for c in rows),
    )
    return solve(f, f.free)


def balanced_data() -> tuple[CNF, tuple[int, ...]]:
    """Six enforcers and four clauses on their ports, with two occurrences per sign."""
    n = len(PORT_ORDER)
    offsets = tuple(n * j for j in range(6))
    cells = tuple(row(shifted(u, x) for x in c) for u in offsets for c in ENFORCER)
    added = tuple(
        tuple(offsets[j] + 1 for j in tr)
        for tr in ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5))
    )
    return (*cells, *added), tuple(u + j for u in offsets for j in PORT_ORDER)


def small(tape: Tape, f: Arms, offset: int, k: int) -> int:
    """Replay a proof on three data enforcers, using no guards."""
    if k < len(ENFORCER):
        return f.recover(tape, GROUP * (offset * len(ENFORCER) + k))
    x, i, j = PORT_STEPS[k - len(ENFORCER)]
    return tape.resolve(
        small(tape, f, offset, i),
        small(tape, f, offset, j),
        offset * len(PORT_ORDER) + x,
    )


def proof_test() -> None:
    """Check a complete covering proof and a proof using just one port clause."""
    data, order = balanced_data()
    require(not sat(data))
    for f, uses in ((Arms(data, order), 1), (Copies(data, order), MAX_REPEATS)):
        tape = Tape(f.cnf, f.order)
        f.print_proof(tape)
        lines, size, peak = tape.check(uses)
        equal(lines, 758 * f.m + 899 if isinstance(f, Copies) else 8 * f.m - 1)
        require(not sat(f.cnf))
        other = Tape(f.cnf, f.order)
        clause = f.m - 4
        prev = f.recover(other, GROUP * clause)
        for j, x in enumerate(data[clause]):
            prev = other.resolve(prev, small(other, f, j, PORT_LENGTH - 1), x)
        equal(other.lines[prev - 1].row, ())
        alt = other.check(len(other.lines), all_inputs=False)
        inputs = {z.left - 1 for z in other.lines if not z.right}
        selected = {i // GROUP for i in inputs if i < GROUP * f.m}
        equal(selected, {*range(3 * len(ENFORCER)), clause})
        require(not sat([data[j] for j in selected]))
        require(not sat([f.cnf[i] for i in inputs]))
        print(
            "Variables",
            f.n,
            "clauses",
            len(f.cnf),
            "width-four lines",
            lines,
            "bytes",
            size,
            "largest multiplicity",
            peak,
            "alternative lines",
            alt[0],
            "inputs",
            len(inputs),
            "projected data",
            len(selected),
        )


def lift_test() -> None:
    """Break a link at each place, using every data assignment on a tiny instance."""
    data = ((1, 2, 3), (1, -2, -3), (-1, 2, -3), (-1, -2, 3))
    order = (2, 3, 1)
    count = 0
    for f in (Arms(data, order), Copies(data, order)):
        for bits, skip in product(range(8), range(f.m)):
            v = f.assign(bits, skip)
            failed = {i for i, c in enumerate(f.cnf) if not any(holds(x, v) for x in c)}
            losers = {
                GROUP * i for i, c in enumerate(data) if not any(holds(x, v) for x in c)
            }
            equal(failed - {GROUP * skip + j for j in range(1, GROUP)}, losers)
            count += 1
    print("Broken-link assignments", count)


def batch(h: LocalExamples, sets: list[set[int]], a: set[int]) -> bool:
    """Decide the exact union on the original variables."""
    group = set[int]().union(*(sets[x] for x in a))
    return sat([h.cnf[i] for i in sorted(group)])


def menu() -> Formula:
    """When just the first clause of a pair is present, one counterexample exists."""
    return Formula(
        3,
        tuple(
            (-1 if x & 1 else 1, -2 if x & 2 else 2, -3 if b ^ (x & 1) else 3)
            for x, b in product(range(4), range(2))
        ),
    )


def subset(mask: int, n: int) -> set[int]:
    """List set bit positions."""
    return {j for j in range(n) if mask >> j & 1}


def union_test() -> None:
    """All winning sets and all subcollections on four candidate labels."""
    g = Network(Code(2, 2), (1, 18))
    basis = LocalExamples(g, menu(), 0)
    marked = [basis.support(i) for i in range(4)]
    count = hits = 0
    for m in range(16):
        absent = sum(2 << (2 * j) for j in range(4) if not (m >> j) & 1)
        h = LocalExamples(g, menu(), absent)
        equal(h.order, basis.order)
        for a, b in zip(h.cnf, basis.cnf, strict=True):
            if a != b:
                equal(a, (-b[0],))
        equal(h.winners(), subset(m, 4))
        equal([h.support(i) for i in range(4)], marked)
        for p in range(16):
            labels = subset(p, 4)
            union = set[int]().union(*(marked[x] for x in labels))
            equal(h.labels(union), labels)
            bad = not batch(h, marked, labels)
            equal(bad, bool(p & m), p, m)
            hits += bad
            count += 1
    print(
        "Marked formula",
        basis.n,
        "variables",
        len(basis.cnf),
        "clauses",
        "sets",
        list(map(len, marked)),
        "batches",
        count,
        "contradictions",
        hits,
    )


def failed_union() -> None:
    """Try a crowded board where two losing words cover a winner."""
    g = Network(Code(2, 1), (1, 2, 4, 8, 16))
    h = LocalExamples(g, Formula(7, ((1, 2, 6), (3, 7, -6), (4, 5, -7))), 0)
    sets = [h.support(i) for i in range(1 << g.p)]
    equal(h.winners(), {0})
    require(sets[0] <= sets[6] | sets[8])
    equal(
        [batch(h, sets, a) for a in ({0}, {6}, {8}, {6, 8})], [False, True, True, False]
    )
    print(
        "Crowded fixture",
        len(sets),
        "words",
        2 * len(g.layer[(g.p, END, 0)]),
        "leaf rows, two satisfiable sets cover all",
        len(sets[0]),
        "inputs for word 0",
    )


def separation_test() -> None:
    """Every two-dimensional binary subspace of the eight-bit field."""
    code = Code(16, 1)
    q = len(code.seeds)
    total = checks = lost = 0
    for x, y in combinations(range(1, SIZE), 2):
        if x ^ y < y:
            continue
        dim = 4
        widths = [
            len({code.table[(w, s)] for w in (0, x, y, x ^ y)}) for s in code.seeds
        ]
        total += 1
        require(all(m == dim or 2 * m <= dim for m in widths))
        if 7 * q * dim <= 8 * sum(widths):
            bad = q - widths.count(dim)
            require(4 * bad <= q)
            checks += 1
            lost = max(lost, bad)
    equal(total, (SIZE - 1) * (SIZE - 2) // 6)
    require(checks and lost)
    print(
        "Binary planes",
        total,
        "sufficient expansion",
        checks,
        "most bad seeds",
        lost,
        "of",
        q,
    )


def questions(d: int, t: int, mask: int) -> int:
    """Test all members of a half at once. A negative answer means some core."""
    lo, hi, n = 0, d, 0
    while hi - lo > t:
        mid = (lo + hi) // 2
        if mask & (((1 << mid) - 1) ^ ((1 << lo) - 1)):
            hi = mid
        else:
            lo = mid
        n += 1
    require(any((mask >> j) & 1 for j in range(lo, hi)))
    return n


def queries_test() -> None:
    """Every nonempty pattern, candidate count and target list size through 12."""
    count = 0
    for d in range(2, 13):
        for t in range(1, d):
            q = max(questions(d, t, mask) for mask in range(1, 1 << d))
            require((1 << (q - 1)) * t < d <= (1 << q) * t)
            count += (1 << d) - 1
    print("Group-query checks", count)


def main() -> None:
    """Use only small fixtures and keep the proof bytes in memory."""
    proof_test()
    lift_test()
    separation_test()
    queries_test()
    union_test()
    failed_union()


if __name__ == "__main__":
    main()
