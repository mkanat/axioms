"""Deterministic tests, without a SAT library or external data. Run as a module."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import suppress
from itertools import combinations_with_replacement, permutations, product
from typing import TYPE_CHECKING

from . import (
    activate,
    algebra,
    binary,
    books,
    check_saving,
    cuts,
    depth,
    dual,
    families,
    forcing,
    interpolate,
    machine,
    mass,
    matching,
    paths,
    pieces,
    prefix,
    resolution,
    traces,
)
from .books import FREE, REPLIES, Formula, compatible, truth
from .circuit import Circuit
from .compile import min_fill, positive, symbolic, table
from .tractable import horn, linear, solve_linear

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Pins


def equal(actual: object, expected: object, *where: object) -> None:
    """Keep checks enabled even under python -O."""
    if actual != expected:
        raise ArithmeticError(f"{actual!r} differs from {expected!r} on {where!r}")


def require(condition: object, *where: object) -> None:
    """Require a true statement, retaining its input if it fails."""
    if not condition:
        raise ArithmeticError(f"Failed on {where!r}")


def formulas() -> Iterator[Formula]:
    """Two targets, all multisets of at most three three-slot rows."""
    rows = list(combinations_with_replacement((-1, 1, -2, 2), 3))
    for m in range(4):
        for clauses in combinations_with_replacement(rows, m):
            yield Formula.padded(2, clauses)


def check_network(f: Formula, c: Circuit, pins: Pins, *, expected: bool) -> None:
    """Check evaluation, forward rules and extraction of a strict witness."""
    equal(c.evaluate(pins), expected, f, pins)
    equal(c.replay(pins), expected, f, pins)
    bits = c.witness(pins)
    equal(bits is not None, expected, f, pins)
    if bits is not None:
        require(f.satisfies(bits) and compatible(bits, pins), f, pins, bits)


def check_books() -> None:
    """Include ties and the invalid fourth code. Test both possible orders."""
    for signs in product(REPLIES, repeat=7):
        require(books.check_plane(signs), signs)
    direct = count = paths = trials = 0
    for f in formulas():
        count += 1
        tape = f.book_bits()
        m = len(f.clauses)
        equal(books.parse(tape), f)
        equal(books.parse(tape + "0"), None)
        equal(len(tape) - len(f.input_bits()), 1 + m * (3 * f.n + 10 + m))
        solutions = f.solutions()
        if m <= 1 or (m == binary.BINARY and all(len(set(c)) == 1 for c in f.clauses)):
            direct += 1
            equal(
                books.answers(f, f.free, expand=True),
                set(REPLIES) if solutions else {1},
                f,
            )
        both = [
            build(f, order)[0]
            for build in (table, symbolic)
            for order in ((1, 2), (2, 1))
        ]
        for c in both:
            equal(c.shared_inputs(), (0, 0), f)
        is_binary = all(len(set(c)) <= binary.BINARY for c in f.clauses)
        for pins in product(range(4), repeat=2):
            expected = truth(solutions, pins)
            for c in both:
                check_network(f, c, pins, expected=expected)
                trials += 1
            if 0 not in pins:
                equal(
                    books.answers(f, pins), set(REPLIES) if expected else {1}, f, pins
                )
                if is_binary:
                    paths += 1
                    result = binary.decide(f, pins)
                    equal(isinstance(result, int), expected, f, pins)
                    if isinstance(result, binary.Conflict):
                        require(result.checks(binary.graph(f, pins)))
    equal((count, direct, trials, paths), (1771, 31, 113344, 8721))
    for tape in ("", "0", "000", "00a", "01", "0100"):
        equal(books.parse(tape), None)
    print(
        f"{count} formulas, {direct} full selector expansions, {trials} circuit queries, {paths} SCC tests"
    )


def check_families() -> None:
    """Check specialised constructors, shared subexpressions and renamings."""
    empty = Formula(0, ())
    f = families.multiplex()
    for g in (
        empty,
        Formula(3, ()),
        families.pairs(2),
        f,
        families.grid(2),
        families.chain(3),
        families.pigeons(2),
    ):
        sol = g.solutions()
        order, _ = min_fill(g)
        nets = [
            table(g, order)[0],
            symbolic(g, order)[0],
            symbolic(g, order, local=False, factor=False)[0],
        ]
        if all(x > 0 for row in g.clauses for x in row):
            nets.append(positive(g)[0])
        if all(len({v for v in row if v > 0}) <= 1 for row in g.clauses):
            nets.append(horn(g)[0])
        for pins in product(range(4), repeat=g.n):
            for net in nets:
                check_network(g, net, pins, expected=truth(sol, pins))
    _variations(f)
    _affine()
    print(
        "Empty, isolated, Horn, equality, grid, renaming, duplication, mux, pigeonhole and parity tests passed"
    )


def _variations(f: Formula) -> None:
    image, order = families.relabel(f, 31)
    defined, repeated, doubled = (
        families.define(f),
        Formula(f.n, f.clauses * 2),
        families.copy(f),
    )
    nets = [symbolic(g, min_fill(g)[0])[0] for g in (image, defined, repeated, doubled)]
    solutions = f.solutions()
    for pins in product(range(4), repeat=f.n):
        renamed = tuple(pins[order.index(i)] for i in range(1, f.n + 1))
        expected = truth(solutions, pins)
        equal(nets[0].evaluate(renamed), expected)
        equal(nets[1].evaluate((*pins, FREE)), expected)
        equal(nets[2].evaluate(pins), expected)
        equal(
            nets[3].evaluate(pins + pins[::-1]),
            expected and truth(solutions, pins[::-1]),
        )


def _affine() -> None:
    for g, eqs in (families.parity(2), families.parity(3), families.petersen()):
        model = g.solutions()
        net = linear(g.n, eqs)[0]
        masks = (g.free,) if not model else product(range(4), repeat=g.n)
        for pins in masks:
            bits = solve_linear(eqs, pins)
            expected = truth(model, pins)
            equal(bits is not None, expected, g, pins)
            if bits is not None:
                require(bits in model and compatible(bits, pins), g, pins)
            check_network(g, net, pins, expected=expected)


def check_matching(limit: int) -> None:
    """Exhaust all permission codes through side two, all graph inputs through three."""
    total = 0
    for n in range(1, limit + 1):
        f = matching.formula(n)
        solutions = matching.solutions(n)
        require(all(f.satisfies(bits) for bits in solutions))
        basic = matching.compile_matching(n)[0]
        fast = matching.compile_matching(n, shortcut=True)[0]
        if n <= binary.BINARY:
            equal(sorted(f.solutions()), sorted(solutions))
            masks = product(range(4), repeat=f.n)
            for pins in masks:
                expected = truth(solutions, pins)
                equal(basic.evaluate(pins), expected, n, pins)
                equal(fast.evaluate(pins), expected, n, pins)
        if n <= books.SLOTS:
            for graph in range(1 << (n * n)):
                pins = traces.graph_pins(n, graph)
                expected = truth(solutions, pins)
                equal(basic.evaluate(pins), expected, graph)
                equal(fast.evaluate(pins), expected, graph)
                if expected:
                    check_network(f, fast, pins, expected=True)
        for perm in permutations(range(n)):
            total += 1
            traces.trace(basic, perm)
            t = traces.trace(fast, perm)
            equal(t.score(), (0, n * (n - 1) // 2, n), perm)
    big = matching.compile_matching(6)[0]
    for graph in range(16):
        masks = (graph & 3, graph >> 2)
        pins = matching.projection(6, [(3, 0), (1, 2), (4, 1), (5, 5)], masks)
        target = truth(matching.solutions(2), traces.graph_pins(2, graph))
        equal(big.evaluate(pins), target, graph)
    print(
        f"Matching checked on all masks at sides 1 and 2, 16 projections and {total} permutations"
    )


def check_resolution() -> None:
    """Verify prefix budgets, reject corruptions and compare with width two."""
    cnf = resolution.normalize(families.square().clauses)
    start = b"I 1 -1 -2 0\nI 2 -1 2 0\nR 2 1 2 -1 0\nI 3 1 -2 0\n"
    for suffix, bound in ((b"I 4 1 2 0\n", 7), (b"R 4 1 1 -2 0\n", 8)):
        for cache in (False, True):
            equal(
                resolution.finish(cnf, bound - 1, start + suffix, cache=cache)[0], None
            )
            proof = resolution.finish(cnf, bound, start + suffix, cache=cache)[0]
            if proof is None:
                raise ArithmeticError("Missing a prefix extension")
            equal(len(resolution.replay(cnf, proof).lines), bound)
    for bad in (
        start,
        b"I 1 0\n",
        b"R 2 1 2 0\n",
        start + b"R 2 1 2 0\n",
        b"I 1 -2 -1 0\n",
    ):
        with suppress(ValueError):
            resolution.replay(cnf, bad)
            raise ArithmeticError(f"Accepted malformed proof {bad!r}")
    for n in (1, 2, 4, 8):
        f = resolution.normalize(families.decoys(n).clauses)
        simple, narrow = resolution.saturate(f, width=2)
        full, wide = resolution.saturate(f)
        equal(full, simple)
        if full is None or wide.pairs < narrow.pairs:
            raise ArithmeticError("Missing refutation or unexpected decoy result")
        equal(len(resolution.replay(f, full).lines), 2 * n + 1)
    for f in formulas():
        cnf = resolution.normalize(f.clauses)
        result = resolution.saturate(cnf)[0]
        equal(result is None, bool(f.solutions()), f)
    print(
        "Resolution passed on every small formula, the two prefix budgets and decoy chains"
    )


def check_prefix() -> None:
    """Count lines from both sides, including a completely fixed fallback suffix."""
    common: dict[tuple[int, int], tuple[resolution.CNF, bytes]] = {}
    count = 0
    for f in (Formula(0, ()), *formulas()):
        task = prefix.instance(f)
        start, proof = task.write()
        shape = f.n, len(f.clauses)
        pair = (task.clauses, proof[len(start) :])
        equal(pair, common.setdefault(shape, pair), f)
        equal(len(start.splitlines()), 2 * task.u + 4 * len(f.clauses) + 1)
        require(
            all(
                len(c) <= books.SLOTS and sum(x > 0 for x in c) <= 1
                for c in task.clauses
            )
        )
        equal(task.minimum(), task.budget + int(not f.solutions()), f)
        for bits in range(1 << f.n):
            try:
                actual, short = task.write(bits)
            except ValueError:
                require(not f.satisfies(bits), f, bits)
            else:
                require(f.satisfies(bits), f, bits)
                equal(start, actual)
                equal(len(short.splitlines()) + 1, len(proof.splitlines()))
        count += 1
    print(f"{count} Horn prefixes checked with one common suffix per shape")


def cycles(n: int) -> set[int]:
    """Generate the cycle monomials directly, starting at vertex zero."""
    return {
        sum(1 << (i * n + j) for i, j in zip((0, *tail), (*tail, 0), strict=True))
        for tail in permutations(range(1, n))
    }


def check_lift(limit: int) -> None:
    """Check the coefficient identity by inversion and the gadget by exact cover."""
    total = 0
    for n in range(4):
        for m in range(4):
            for bundles in product(range(1, 1 << n), repeat=m):
                total += 1
                expected = {
                    chosen: 1
                    for chosen in range(1 << m)
                    if all(
                        sum((bundles[j] >> i) & 1 for j in algebra.ones(chosen)) == 1
                        for i in range(n)
                    )
                }
                equal(algebra.mobius(n, bundles), expected, n, bundles)
    for n in range(1, limit + 1):
        c = algebra.hamiltonian(n)
        cover = algebra.reduce_circuit(c)
        require(max(map(len, cover.equations)) <= algebra.DEGREE)
        require(max(b.bit_count() for b in cover.incidence()) <= algebra.DEGREE)
        # Compare lists, not sets. A cancellation in characteristic two is a bug.
        equal(sorted(cover.monomials()), sorted(cycles(n)), n)
        if n <= books.SLOTS:
            found = {
                m
                for m in range(1 << (n * n))
                if c.evaluate(tuple(1 + ((m >> i) & 1) for i in range(n * n)))
            }
            equal(found, cycles(n))
    print(
        f"{total} incidence systems interpolated, each cycle occurs once through side {limit}"
    )


def check_cuts() -> None:
    """Count gate additions with complements charged, including joint construction."""
    x, y, z = cuts.inputs(3)
    for n, target, expected in (
        (2, 6, (4, 2, 5)),
        (2, 9, (4, 2, 5)),
        (3, (x & y) | ((255 ^ x) & z), (4, 5, 6)),
        (3, (x & y) | (x & z) | (y & z), (4, 6, 8)),
    ):
        data = cuts.trial(n, target)
        equal(tuple(len(data[k].gates) for k in ("target", "cuts", "joint")), expected)
    for k in range(1, 4):
        f = families.pairs(k)
        equal(cuts.rank(cuts.matrix(f, (1 << k) - 1)), 3**k)
    print("Rational ranks and joint gate minima passed")


def check_machine() -> None:
    """Compare unrolling with two direct simulations, including head reversal."""
    calls = 0
    for program in (machine.PARITY, machine.TURN):
        for n in range(7):
            for steps in range(9):
                c = program.unroll(n, steps)
                for word in range(1 << n):
                    pins = tuple(1 + ((word >> i) & 1) for i in range(n))
                    equal(
                        c.evaluate(pins),
                        program.run(n, word, steps),
                        program,
                        n,
                        word,
                        steps,
                    )
                    calls += 1
    print(f"{calls} direct executions agree with unrolled circuits")


def circuits() -> Iterator[Circuit]:
    """All relations on two variables, both constants and explicit internal negations."""
    yield Circuit(0, (), 0)
    yield Circuit(0, (), 1)
    clauses = tuple(product((-1, 1), (-2, 2)))
    for mask in range(16):
        f = books.Formula.padded(2, (c for i, c in enumerate(clauses) if mask >> i & 1))
        yield table(f, (1, 2))[0]
    yield Circuit(2, (("~", 3, 3), ("&", 6, 6), ("|", 7, 4)), 8)
    yield Circuit(
        3, (("&", 3, 4), ("|", 2, 7), ("~", 8, 8), ("&", 9, 10), ("|", 6, 11)), 12
    )


def check_forcing() -> None:
    """Replay the depth-one path witnesses and both depth-two circuit completions."""
    orders = values = 0
    for r, scores in forcing.orders():
        for i, (forced, solution) in enumerate(forcing.reach(r, scores)):
            require(r.holds(solution, ()), r, solution)
            equal(solution[i] > 0, forced, r, scores, i)
            require(solution[i] != 0, r, scores, i)
            orders += 1
    for net in forcing.networks():
        book = forcing.gates(net)
        truth_values = forcing.evaluate(net)
        supplied = forcing.completion([True] * len(net))
        actual = forcing.completion(truth_values)
        require(book.holds(supplied, ()), net, supplied)
        require(book.holds(actual, ()), net, actual)
        equal([actual[i] > 0 for i in book.ports], truth_values, net)
        require(all(actual[i] != 0 for i in book.ports), net)
        values += len(truth_values)
    print(f"{orders} path tests and {values} wire signs checked")


def check_depth() -> None:
    """Test signed rows including zero and integers larger than a machine word."""
    tree = depth.Builder(2)
    rows = [*product(range(-6, 7), repeat=2), (1 << 250, 1 - 2**46)]
    for a, b in rows:
        tree.add(Counter({0: a, 1: b}), optional=True)
    r = tree.finish()
    count = 0
    for x, y in product(range(-5, 6), repeat=2):
        scores = tree.extend([x, y])
        require(r.holds(scores, ()), x, y)
        equal(
            [scores[j] > 0 for j in r.ports], [a * x + b * y > 0 for a, b in rows], x, y
        )
        count += len(rows)
    print(f"{count} compiled strict signs checked")


def check_records() -> None:
    """Extend every accepted request in the sample to a drawing with the right pins."""
    programs = matrices = 0
    for c in circuits():
        a = activate.compile_record(c)
        r = a.finish()
        w = activate.weights(c.n)
        for pins in product((books.FALSE, books.TRUE, FREE), repeat=c.n):
            active = activate.charges(pins)
            equal(sum(w[i] for i in active), c.n, pins)
            if c.evaluate(pins):
                scores = a.extend(activate.completion(c, pins))
                require(r.holds(scores, active), c, pins)
                programs += 1
    for n in range(1, 6):
        d = mass.threshold(n)
        a = mass.prepare(n, d)
        r = a.finish()
        for x in matching.solutions(n):
            scores = a.extend(mass.completion(n, d, x))
            pins = tuple(1 + ((x >> j) & 1) for j in range(matching.variable_count(n)))
            require(r.holds(scores, mass.charges(pins)), n, x)
            matrices += 1
    print(f"{programs} circuit and {matrices} matching drawings checked")


def main() -> None:
    """Run the standard suite. The optional slow run increases enumeration bounds."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--slow",
        action="store_true",
        help="include larger permutations and exact covers",
    )
    args = parser.parse_args()
    check_machine()
    check_depth()
    check_forcing()
    check_records()
    cut_count = sum(paths.audit(k) for k in range(1, 9 if args.slow else 5))
    graph_count = sum(paths.matrices(k) for k in range(1, 4))
    print(f"{cut_count} path cuts and {graph_count} expanded matching matrices passed")
    equal(
        [interpolate.verify(i) for i in range(1, 4)],
        [(4, 1, 1), (256, 49, 64), (65536, 12049, 20992)],
    )
    print("65,796 rows and 21,057 interpolation certificates checked")
    equal(
        [dual.verify(n) for n in range(1, 4)], [(4, 3, 1), (16, 6, 1), (256, 20, 749)]
    )
    print("276 weighted-test conversions checked at minimum negation counts")
    equal(check_saving.paths(), 627)
    pairs, searches = check_saving.pairs(slow=args.slow)
    equal((pairs, searches), (272, 40) if args.slow else (32, 16))
    print(
        f"627 closed sets, {pairs} formula pairs and {searches} assignment searches passed"
    )
    check_books()
    equal(pieces.square(), {1: 10, 2: 42, 3: 460})
    print(
        "All 512 choices of cells for opposite signs on a three-by-three board passed"
    )
    check_families()
    check_resolution()
    check_prefix()
    check_cuts()
    check_lift(7 if args.slow else 5)
    check_matching(6 if args.slow else 4)


if __name__ == "__main__":
    main()
