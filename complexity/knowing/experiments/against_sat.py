"""Compare independent SAT judgements of the formula and the printed selector book."""

from __future__ import annotations

import subprocess
from collections import Counter
from random import Random
from typing import TYPE_CHECKING

from . import families, machine, matching
from .books import FALSE, FREE, TRUE, Formula, compatible, parse
from .check import check_network, equal, require
from .compile import min_fill, symbolic, table
from .tractable import linear, solve_linear

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Pins

SAT, UNSAT = 10, 20
SEED = 1357911


def solve(f: Formula, pins: Pins) -> bool:
    """Invoke CaDiCaL from scratch. No failure, missing model or timeout is an answer."""
    units = [(i if p == TRUE else -i,) for i, p in enumerate(pins, 1) if p != FREE]
    require(len(pins) == f.n and all(p in {FALSE, TRUE, FREE} for p in pins))
    clauses = [*f.clauses, *units]
    source = f"p cnf {f.n} {len(clauses)}\n" + "".join(
        " ".join(map(str, row)) + " 0\n" for row in clauses
    )
    result = subprocess.run(
        ["cadical", "-q"],
        input=source,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if result.returncode == UNSAT and "s UNSATISFIABLE" in result.stdout:
        return False
    if result.returncode != SAT or "s SATISFIABLE" not in result.stdout:
        raise RuntimeError(f"No SAT decision: {result.returncode} {result.stderr}")
    model = [
        int(x)
        for line in result.stdout.splitlines()
        if line.startswith("v ")
        for x in line.split()[1:]
    ]
    bits = sum(1 << (i - 1) for i in model if i > 0)
    require(f.satisfies(bits) and compatible(bits, pins), f, pins, model)
    return True


def requests(f: Formula, rng: Random, count: int) -> Iterator[Pins]:
    """Test the empty restriction, random sparse restrictions and total assignments."""
    yield f.free
    for trial in range(count):
        yield tuple(
            rng.choice((FALSE, TRUE)) if trial == 0 or rng.randrange(8) == 0 else FREE
            for _ in range(f.n)
        )


def general(results: Counter[str], rng: Random) -> None:
    """Compare the two constructors, the raw SAT call and the Q-negative query."""
    for planted in (False, True):
        for seed in range(6):
            f = families.random_formula(14, 60, seed, planted=planted)
            equal(parse(f.book_bits()), f)
            book = Formula(f.n + len(f.clauses) + 1, f.rows)
            order, _ = min_fill(f)
            nets = [table(f, order)[0], symbolic(f, order)[0]]
            for pins in requests(f, rng, 8):
                expected = solve(f, pins)
                equal(
                    solve(book, (*pins, FALSE, *((FREE,) * len(f.clauses)))),
                    expected,
                    seed,
                    pins,
                )
                for c in nets:
                    check_network(f, c, pins, expected=expected)
                results[f"random {planted=} {expected=}"] += 1


def specialised(results: Counter[str], rng: Random) -> None:
    """Pins apply to the prefix variables too. Check the returned full witness."""
    for n in (3, 4, 5, 6, 7):
        f = matching.formula(n)
        nets = [matching.compile_matching(n, shortcut=b)[0] for b in (False, True)]
        for pins in requests(f, rng, 11):
            expected = solve(f, pins)
            for c in nets:
                check_network(f, c, pins, expected=expected)
            results[f"matching {expected=}"] += 1
    for f, eqs in (families.parity(12), families.petersen()):
        c = linear(f.n, eqs)[0]
        for pins in requests(f, rng, 11):
            expected = solve(f, pins)
            check_network(f, c, pins, expected=expected)
            equal(solve_linear(eqs, pins) is not None, expected)
            results[f"parity {expected=}"] += 1


def universal(results: Counter[str]) -> None:
    """Use the same universal book for every formula of a given shape."""
    for n, m in ((3, 12), (8, 36), (16, 69)):
        u = families.universal(n, m)
        for seed in range(20):
            f = families.random_formula(n, m, seed)
            expected = solve(f, f.free)
            equal(solve(u, families.program(f, u)), expected, f)
            results[f"universal {expected=}"] += 1
    for program in (machine.PARITY, machine.TURN):
        n, steps = 5, 8
        c = program.unroll(n, steps)
        f = machine.as_formula(c)
        for word in range(1 << n):
            inputs = tuple(1 + ((word >> i) & 1) for i in range(n))
            pins = inputs + (FREE,) * (f.n - n)
            expected = program.run(n, word, steps)
            equal(solve(f, pins), expected, word)
            results[f"machine {expected=}"] += 1


def main() -> None:
    """Generate cases by seed. A reported count is a count of requests, not solver calls."""
    print(
        "CaDiCaL",
        subprocess.check_output(
            ["cadical", "--version"], text=True, timeout=30
        ).strip(),
        "seed",
        SEED,
    )
    rng = Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable test data
    results: Counter[str] = Counter()
    general(results, rng)
    specialised(results, rng)
    universal(results)
    for label, count in sorted(results.items()):
        print(label, count)
    print(f"Verified {results.total()} requests")


if __name__ == "__main__":
    main()
