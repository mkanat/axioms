"""Untimed cross-checks of all four-Entity trials and both follow-up workloads."""

from __future__ import annotations

import sys
from fractions import Fraction
from importlib import import_module
from itertools import combinations, permutations, product
from pathlib import Path
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms.analyze import read
from ai.inference.experiments.algorithms.cases import mixed, unstructured
from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.matching import Matching

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Case, Point, Row


z3 = import_module("z3")


def _vector(p: Point, ids: tuple[int, ...]) -> tuple[Fraction, ...]:
    if isinstance(p, int):
        return tuple(Fraction(i == p) for i in ids[1:])
    return tuple(
        (x + y) / 2 for x, y in zip(_vector(p[0], ids), _vector(p[1], ids), strict=True)
    )


def _possible(case: Case, sign: int, ids: tuple[int, ...]) -> bool | None:
    # Direct Gram variables for B,C,D with A=0 and B dot B=1.
    u, v, x, y, w = z3.Reals("u v x y w")
    matrix = ((1, u, v), (u, x, w), (v, w, y))
    solver = z3.SolverFor("QF_NRA")
    solver.set(timeout=500)
    # The remaining 2x2 matrix after eliminating B must be PSD.
    a = x - u * u
    b = y - v * v
    solver.add(a >= 0, b >= 0, a * b >= (w - u * v) ** 2)

    # The optional Z3 package returns untyped symbolic expressions.
    def squared(p: Point, q: Point):  # pyrefly: ignore[unannotated-return]
        delta = [i - j for i, j in zip(_vector(p, ids), _vector(q, ids), strict=True)]
        return z3.Sum(
            [
                matrix[i][j] * z3.RealVal(str(delta[i] * delta[j]))
                for i, j in product(range(3), repeat=2)
                if delta[i] * delta[j]
            ]
        )

    for i, j in combinations(ids, 2):
        solver.add(squared(i, j) > 0)
    for p, q, r, value in [*case.facts, (*case.questions[0], sign)]:
        d = squared(p, q) - squared(p, r)
        solver.add(d == 0 if not value else d * value > 0)
    result = solver.check()
    return None if result == z3.unknown else result == z3.sat


def by_gram(case: Case) -> frozenset[int]:
    """Independently test all signs without pruning or using a known tie."""
    allowed: set[int] = set()
    for sign in (-1, 0, 1):
        for ids in permutations(range(4)):
            possible = _possible(case, sign, ids)
            if possible is not None:
                if possible:
                    allowed.add(sign)
                break
        else:
            raise TimeoutError("All 24 permutations exhausted")
    return frozenset(allowed)


def relabel_and_retry(case: Case) -> frozenset[int]:
    """Retry with equivalent permutations if a particular elimination order stalls."""
    for labels in permutations(range(4)):

        def relabel(p: Point, ids: tuple[int, ...] = labels) -> Point:
            if isinstance(p, int):
                return ids[p]
            return relabel(p[0], ids), relabel(p[1], ids)

        facts = [(relabel(p), relabel(x), relabel(y), v) for p, x, y, v in case.facts]
        p, x, y = case.questions[0]
        try:
            return Hybrid(facts, timeout_ms=500).answer(
                relabel(p), relabel(x), relabel(y)
            )
        except TimeoutError:
            print("Retrying after", labels, file=sys.stderr)
    raise TimeoutError("All labelings exhausted")


def check_collections(path: Path) -> None:
    """Compare the follow-up against the independent linear encoding as well."""
    table = read(path, extra=True)
    for name in ("full", "sparse"):
        for i, t in table[(name, "Ideals")].items():
            case = unstructured(t.seed, sparse=name == "sparse")
            graph = Closure(cast("list[Row]", case.facts))
            linear = Linear(case.facts)
            matching = Matching(graph)
            ideals = Ideals(graph)
            count = 0
            for query in case.questions:
                answer = linear.answer(*query)
                if answer != ideals.answer(*query) or answer != matching.answer(*query):
                    raise ValueError((name, t.seed, query))
                count += int(len(answer) == 1)
            if count != t.counts[0]:
                raise ValueError((name, t.seed, count))
            print(name, i, "checked", len(case.questions), flush=True)


def main() -> None:
    """Require exact agreement and reproduce each recorded completion's size."""
    check_collections(Path(sys.argv[2]))
    table = read(Path(sys.argv[1]))
    for i, t in table[("mixed", "Hybrid")].items():
        case = mixed(t.seed, partial=False)
        answer = relabel_and_retry(case)
        direct = by_gram(case)
        if direct != answer or not case.reference[0] <= direct:
            raise ValueError((t.seed, direct, answer))
        for method in ("Hybrid", "Euclidean"):
            record = table[("mixed", method)][i]
            if not record.missed and record.counts[len(answer) - 1] != 1:
                raise ValueError((method, i, record, answer))
        print(i, t.seed, sorted(answer), flush=True)


if __name__ == "__main__":
    main()
