"""Test both filters on synthetic threshold inputs, including wrong count guesses.

CaDiCaL supplies the information needed to manufacture the synthetic inputs.
It also checks the final search questions against the paired selector rows.
This is a test fixture, not an efficient way to construct threshold inputs.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from itertools import product

from . import batch, batch_tape
from .against_sat import solve
from .books import FALSE, FREE, Formula, parse
from .check import equal, require

NO = Formula.padded(1, [(1,), (-1,)])
MANY = Formula.padded(3, [(1, -2), (1, 2, 3)])


def checked(f: Formula, *, expected: bool) -> bool:
    """Check the SAT instance and the question with Q set to negative."""
    equal(parse(f.book_bits()), f)
    rows = Formula(f.n + 1 + len(f.clauses), f.rows)
    equal(solve(f, f.free), expected)
    observed = solve(rows, (*f.free, FALSE, *((FREE,) * len(f.clauses))))
    equal(observed, expected)
    return observed


def trial(problems: tuple[Formula, ...], totals: Counter[str]) -> None:
    """Hide a small majority reduction behind a feature-supplier interface."""
    m = len(problems)
    truth = sum(int(bool(f.solutions())) << i for i, f in enumerate(problems))
    yes = tuple(a for a in range(1 << m) if a & truth == a)

    @cache
    def features(k: int, q: int) -> batch.Row:
        expected = any(a.bit_count() == k and (a & q).bit_count() % 2 for a in yes)
        actual = checked(batch_tape.question(problems, k, q), expected=expected)
        totals["mask questions"] += 1
        # The sparse set is {0, 2}. A no is exactly a tie. Vary both
        # query names to exercise separation among unrelated columns.
        codes = (0, 2) if actual else (2 * (q & 1), 1 + 2 * ((k + q.bit_count()) & 1))
        return (*(int(i in codes) for i in range(4)), -len(codes), 1)

    def ask(choices: batch.Labels) -> bool:
        totals["comparisons"] += 1
        return checked(
            batch_tape.ask(problems, choices), expected=any(a in yes for a in choices)
        )

    for name, test in (
        ("LP", batch.feasible),
        ("energy", batch.energy(16 * 2 + 5, 2 + 2**2 + 1)),
    ):
        found = batch.census(m, features, test)
        require(truth in found)
        before = totals["comparisons"]
        reply = batch.recover(m, found, ask)
        equal(reply.answer, truth)
        equal(reply.calls, totals["comparisons"] - before)
        require(reply.calls <= ((m + 1) * len(found) - 1).bit_length())
        totals[name + " candidates"] += len(found)
    totals["batches"] += 1


def main() -> None:
    """Check every answer vector through size three, or four with --slow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slow", action="store_true")
    opt = parser.parse_args()
    totals: Counter[str] = Counter()
    require(len(MANY.solutions()) > 1)
    for m in range(5 if opt.slow else 4):
        for inputs in product((NO, MANY), repeat=m):
            trial(inputs, totals)
    print(dict(totals))


if __name__ == "__main__":
    main()
