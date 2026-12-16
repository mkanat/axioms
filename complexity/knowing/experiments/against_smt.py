"""Solve the raw depth-two decisions with Z3, independently of their source circuits."""

from __future__ import annotations

import argparse
import subprocess
from itertools import product
from random import Random
from typing import TYPE_CHECKING

from . import activate, books, forcing, mass, matching
from .books import FALSE, FREE, TRUE
from .check import circuits, equal, require
from .depth import TRIPLE

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from .books import Pins
    from .depth import Record

SEED = 735231
ALL_PINS_LIMIT = 2
type Case = tuple[tuple[int, ...], bool]


def solve(r: Record, cases: Sequence[Case], *, counter: bool = False) -> None:
    """Recover the inequalities directly from each subject's nesting."""
    text = ["(set-logic QF_LRA)"]
    text.extend(f"(declare-const x{i} Real)" for i in range(r.count))
    for d in r.decisions:
        # After clearing denominators the outer member of a triple occurs twice.
        terms = [f"x{i}" for i in d.names]
        if len(terms) == TRIPLE:
            terms.append(terms[-1])
        lhs = terms[0] if len(terms) == 1 else f"(+ {' '.join(terms)})"
        op = ">" if d.positive else "<"
        text.append(f"(assert ({op} {lhs} 0))")
    query = "<=" if counter else ">"
    for i, name in enumerate(r.ports):
        text.extend(
            (f"(declare-const p{i} Bool)", f"(assert (=> p{i} ({query} x{name} 0)))")
        )
    for added, _ in cases:
        flags = " ".join(f"p{i}" for i in added)
        text.append(f"(check-sat-assuming ({flags}))")
    result = subprocess.run(
        ["z3", "-in", "-smt2", "-memory:224", "-T:40"],
        input="\n".join(text) + "\n",
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    lines = result.stdout.splitlines()
    if result.returncode or len(lines) != len(cases):
        raise RuntimeError(
            f"Z3 failed ({result.returncode}) {result.stderr[-500:]} {lines[-5:]}"
        )
    for (added, ok), line in zip(cases, lines, strict=True):
        equal(line, "sat" if ok else "unsat", added, r.count)


def programs() -> int:
    """Check every legal request, regardless of which result is expected."""
    total = 0
    for c in circuits():
        a = activate.compile_record(c)
        r = a.finish()
        cases: list[Case] = []
        for pins in product((FALSE, TRUE, FREE), repeat=c.n):
            active = activate.charges(pins)
            ok = c.evaluate(pins)
            cases.append((active, ok))
        solve(r, cases)
        total += len(cases)
    return total


def hall(n: int) -> Pins:
    """Forbid a maximum rectangle while leaving all prefix flags unconstrained."""
    height = (n + 1) // 2
    width = n + 1 - height
    return tuple(
        FALSE if i // n < height and i % n < width else FREE
        for i in range(matching.variable_count(n))
    )


def requests(n: int, *, slow: bool) -> Iterator[Pins]:
    """Cover pin and graph inputs, including a threshold counterexample."""
    m = matching.variable_count(n)
    if n == 1 or (slow and n == ALL_PINS_LIMIT):
        yield from product((FALSE, TRUE, FREE), repeat=m)
    else:
        yield hall(n)
        yield (FREE,) * m
        for sol in matching.solutions(n):
            yield tuple(1 + ((sol >> i) & 1) for i in range(m))
        rng = Random(SEED + n)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - deterministic test samples
        for _ in range(30):
            yield tuple(
                rng.choice((FALSE, TRUE, FREE, FREE, FREE, FREE)) for _ in range(m)
            )
        if slow:
            for edges in range(1 << (n * n)):
                yield tuple(FREE if edges >> i & 1 else FALSE for i in range(n * n)) + (
                    FREE,
                ) * (m - n * n)


def matrices(*, slow: bool) -> int:
    """Test with the minimum valid integer coefficient and with one less."""
    total = 0
    for n in (1, 2, 3):
        sols = matching.solutions(n)
        target = mass.threshold(n)
        r = mass.prepare(n, target).finish()
        cases = [
            (mass.charges(p), books.truth(sols, p)) for p in requests(n, slow=slow)
        ]
        solve(r, cases)
        require(not books.truth(sols, hall(n)))
        solve(mass.prepare(n, target - 1).finish(), [(mass.charges(hall(n)), True)])
        total += len(cases) + 1
    return total


def individual_queries() -> int:
    """Find a nonpositive answer or rule it out for each query in Theorem 13."""
    total = 0
    for record, scores in forcing.orders():
        cases = [
            ((j,), not yes) for j, (yes, _) in enumerate(forcing.reach(record, scores))
        ]
        solve(record, cases, counter=True)
        total += len(cases)
    for net in forcing.networks():
        cases = [((j,), not yes) for j, yes in enumerate(forcing.evaluate(net))]
        solve(forcing.gates(net), cases, counter=True)
        total += len(cases)
    return total


def main() -> None:
    """Keep independent timeouts and memory limits for each solver call."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--slow",
        action="store_true",
        help="include every two-by-two request and every three-by-three graph",
    )
    args = parser.parse_args()
    print(f"{programs()} circuit requests passed", flush=True)
    print(f"{matrices(slow=args.slow)} matching requests passed", flush=True)
    print(f"{individual_queries()} necessity queries passed")


if __name__ == "__main__":
    main()
