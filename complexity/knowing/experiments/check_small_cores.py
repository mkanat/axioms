"""Cross-check the routing, sparse refutations and extraction on explicit toy instances."""

from __future__ import annotations

from itertools import combinations, permutations, product
from random import Random
from typing import TYPE_CHECKING

from .books import Formula
from .check import equal, require
from .check_prefix_proofs import signs
from .regular_proofs import Regular
from .reserve_positions import Registry
from .route_codes import SIZE, Code, decode, evaluate, roots, trim
from .route_inspection import Reader, project
from .route_network import END, Network
from .route_refutation import Instance, Refutation, slice_proof, sparse_copy

if TYPE_CHECKING:
    from .books import Clause
    from .prefix_proofs import Proof

ALL = (1 << 8) - 1


def matching_test() -> None:
    """Check all orders of six inspections, a deletion and three word requests."""
    rows = {i: frozenset((0, *range(1 + 4 * i, 5 + 4 * i))) for i in range(4)}
    count = idle = found = peak = 0
    for order in permutations((0, 1, 2, 3, 5, 6)):
        book = Registry(rows, 2, 2)
        known: dict[int, int | None] = {}
        for y in order:
            who = book.inspect(y)
            known[y] = who
            idle += who is None
            found += who is not None
            equal({i: book.owner.get(i) for i in known}, known)
            book.validate(4)
            count += 1
        drop = set(order[::2])
        known = {y: a for y, a in known.items() if y not in drop}
        book.trim(set(known), {x for x in known.values() if x is not None})
        book.validate(4)
        count += 1
        for x in (3, 1, 0):
            book.serve(x)
            equal({i: book.owner.get(i) for i in known}, known)
            book.validate(4)
            count += 1
        peak = max(peak, book.peak)
    require(idle and found and peak > 1)
    print(
        "Reservation states",
        count,
        "idle",
        idle,
        "occupied",
        found,
        "largest batch",
        peak,
    )


def roots_test() -> None:
    """Compare trace splitting with a scan, including repeated roots and constants."""
    source = Random(95)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - fixed test polynomials
    cases = [
        [1],
        [0, 0, 1],
        [1, 0, 1],
        [0, 1, 0, 0, 1],
        [0, 1] + [0] * (SIZE - 2) + [1],
    ]
    cases.extend(
        trim([source.randrange(SIZE) for _ in range(i)]) for i in range(2, 130)
    )
    for c in cases:
        equal(roots(c), {x for x in range(SIZE) if not evaluate(c, x)})
    print("Polynomial root sets checked", len(cases))


def address_test() -> None:
    """Check every subset of eight keys, then recover from incomplete noisy lists."""
    q, r, degree = 16, 3, 2
    code = Code(q, r)
    keys = range(1 << r)
    expansions = decodings = 0
    for part in range(r + 1):
        sample = [code.samples(x, part) for x in keys]
        for count in range(1, len(keys) + 1):
            for group in combinations(sample, count):
                size = len(set().union(*group))
                require(size >= count * (q - r) ** 2)
                expansions += 1
        threshold = r + degree
        for x in range(0, SIZE, 17):
            subset = code.seeds[:threshold]
            seen = {
                (s, t, code.tag(x, s, t, part)) for s, t in product(subset, repeat=2)
            }
            seen.update((s, s, code.tag(x ^ 1, s, s, part)) for s in code.seeds[-6:])
            f = decode(seen, r, degree)
            require(len(f) <= 1 << r)
            candidates = roots(f)
            equal(candidates, {z for z in range(SIZE) if not evaluate(f, z)})
            eligible = {
                z
                for z in range(SIZE)
                if sum(
                    sum((s, t, code.tag(z, s, t, part)) in seen for s in code.seeds)
                    >= threshold
                    for t in code.seeds
                )
                >= threshold
            }
            require(x in eligible and eligible <= candidates)
            decodings += 1
    print("Mixed address expansions", expansions, "list recoveries", decodings)


def used(proof: Proof) -> set[Clause]:
    """Erase the derivation, leaving only the cited input clauses."""
    return {z.row for z in proof.lines if not z.right}


def inspection_test() -> None:
    """Allow enough room for all prefixes so we can check even a complete model."""
    # At seed zero these three basis vectors have tags 100,010,001.
    # At seed one the tags are 110,011,001. All mixed maps are triangular.
    graph = Network(Code(2, 3), (253, 216, 192))
    menu = signs()
    full = Instance(graph, menu, ALL)
    settings = [{y: (y + offset) % 4 for y in graph.sites} for offset in range(4)]
    for f in settings:
        model = Reader(full, f).read(set(full.cnf))
        if isinstance(model, int):
            raise TypeError("Expected a model when all source clauses were present")
        equal(len(model), full.n)
    print(
        "Full models of the roomy control",
        len(settings),
        "variables",
        full.n,
        "clauses",
        len(full.cnf),
    )
    peak = 0
    for i in range(len(menu.clauses)):
        g = Instance(graph, menu, ALL ^ (1 << i))
        equal(g.order, full.order)
        (witness,) = (x for x in range(8) if g.satisfies(x))
        task = Refutation(g, witness)
        pi = slice_proof(task.finish())
        pi.verify(g.order)
        core = used(pi)
        if not i:
            print(
                "Roomy switch, rows visited",
                len(task.done),
                "of",
                len(g.nodes),
                "inputs",
                len(core),
                "lines",
                len(pi.lines),
            )
        for f in settings:
            equal(Reader(g, f).read(core), witness)
            x, memory = Reader(g, f).walk(pi)
            equal(x, witness)
            peak = max(peak, memory)
    print(
        "Core extractions and proof walks",
        len(menu.clauses) * len(settings),
        "each, peak cells",
        peak,
    )


def capacity_test() -> None:
    """Check the short proofs on an instance with fewer leaf rows than words."""
    graph = Network(Code(2, 1), (1, 2, 4, 8, 16))
    menu = Formula(graph.p, signs().clauses)
    leaves = 2 * len(graph.layer[(graph.p, END, 0)])
    require(leaves < (1 << graph.p))
    full = Instance(graph, menu, ALL)
    require(not any(full.satisfies(x) for x in range(1 << graph.p)))
    for i in range(len(menu.clauses)):
        g = Instance(graph, menu, ALL ^ (1 << i))
        equal(g.order, full.order)
        changed = [(a, b) for a, b in zip(g.cnf, full.cnf, strict=True) if a != b]
        ((left, right),) = changed
        equal(left, (-right[0],))
        witness = next(x for x in range(1 << graph.p) if g.satisfies(x))
        pi = slice_proof(Refutation(g, witness).finish())
        pi.verify(g.order)
        if not i:
            print(
                "Capacity test, leaves",
                leaves,
                "words",
                1 << graph.p,
                "clauses",
                len(g.cnf),
                "inputs",
                len(used(pi)),
                "lines",
                len(pi.lines),
            )


def regular_test() -> None:
    """Replay after enforcing four occurrences, check sign swaps and erase the proof."""
    graph = Network(Code(2, 1), (1,))
    menu = Formula.padded(1, [(1,), (-1,)])
    full = Instance(graph, menu, 3)
    base = Regular(full, frozenset(full.switches))

    def shape(h: Regular) -> list[Clause]:
        return sorted(h.cnf, key=lambda c: tuple(map(abs, c)))

    before = shape(base)
    touched: set[int] = set()
    for witness in (0, 1):
        g = Instance(graph, menu, 2 - witness)
        h = Regular(g, frozenset(g.switches))
        equal(h.order, base.order)
        a, b = [
            (x, y)
            for c, d in zip(before, shape(h), strict=True)
            for x, y in zip(c, d, strict=True)
            if x != y
        ]
        equal(a, (-b[0], -b[1]))
        equal(a[0], -a[1])
        touched.add(abs(a[0]))
        raw = slice_proof(Refutation(g, witness).finish())
        pi = sparse_copy(h, raw)
        length = len(pi.verify(h.order))
        subset = project(h, used(pi))
        equal(subset, used(raw))
        for trial in range(4):
            equal(
                Reader(g, {y: (y + trial) % 4 for y in graph.sites}).read(subset),
                witness,
            )
        if not witness:
            print(
                "Balanced, N",
                h.n,
                "clauses",
                len(h.cnf),
                "inputs",
                len(used(pi)),
                "lines",
                len(pi.lines),
                "bytes",
                length,
            )
    equal(len(touched), len(menu.clauses))


def main() -> None:
    """Exercise all independent checks."""
    matching_test()
    roots_test()
    address_test()
    inspection_test()
    capacity_test()
    regular_test()


if __name__ == "__main__":
    main()
