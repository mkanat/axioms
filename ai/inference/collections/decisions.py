"""Exact inference with a finite menu of questions. Requires the Z3 executable.

Labels are 0 through n-1. The judge is in the middle of a question.
See decisions.md for the mathematical argument and examples.
"""

from __future__ import annotations

import re
import subprocess
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import gcd, lcm

type Participant = int | tuple[Participant, Participant]
type Question = tuple[Participant, Participant, Participant]
type Fact = tuple[Question, int]
type Row = tuple[int, ...]


@cache
def _mark(n: int, p: Participant) -> tuple[Fraction, ...]:
    if isinstance(p, int):
        if p not in range(n):
            raise ValueError("Label outside the universe")
        return tuple(Fraction(i == p) for i in range(n))
    a, b = (_mark(n, child) for child in p)
    if a == b:
        raise ValueError("A Collection requires two distinct contributions")
    return tuple((x + y) / 2 for x, y in zip(a, b, strict=True))


def _participates(n: int, q: Question) -> bool:
    marks = [_mark(n, p) for p in q]
    return len(set(marks)) == 3 and sum(any(x) for x in zip(*marks, strict=True)) >= 3


@cache
def coefficients(n: int, q: Question) -> Row:
    """Express the comparison as a linear form in squared lengths."""
    a, b, c = (_mark(n, p) for p in q)
    if not _participates(n, q):
        raise ValueError("The question fails Participation")
    left = [x - y for x, y in zip(a, b, strict=True)]
    right = [x - y for x, y in zip(c, b, strict=True)]
    form = [
        right[i] * right[j] - left[i] * left[j] for i, j in combinations(range(n), 2)
    ]
    scale = lcm(*(x.denominator for x in form))
    raw = [int(x * scale) for x in form]
    divisor = gcd(*raw) or 1
    return tuple(x // divisor for x in raw)


def individual(n: int) -> tuple[Question, ...]:
    """List each individual question once."""
    return tuple(
        (i, j, k)
        for j in range(n)
        for i, k in combinations(range(n), 2)
        if j not in {i, k}
    )


def ordering(n: int) -> tuple[Question, ...]:
    """Compare each pair of individual differences once."""
    extra: list[Question] = []
    for (a, b), (c, d) in combinations(combinations(range(n), 2), 2):
        if len({a, b, c, d}) == 4:
            extra.append(((b, c), (a, c), (a, d)))
    return individual(n) + tuple(extra)


def simple(n: int) -> tuple[Question, ...]:
    """List individual and simple-pair questions, removing equivalent tests."""
    participants: list[Participant] = list(range(n))
    participants.extend(combinations(range(n), 2))
    questions: dict[Row, Question] = {}
    for judge in participants:
        for a, b in combinations(participants, 2):
            q = (a, judge, b)
            if _participates(n, q):
                row = coefficients(n, q)
                questions.setdefault(max(row, tuple(-x for x in row)), q)
    return tuple(questions.values())


def _sum(terms: list[str]) -> str:
    return f"(+ {' '.join(terms)})" if len(terms) > 1 else next(iter(terms), "0")


def _gram(n: int) -> list[str]:
    """Keep the comparison tests linear by using squared lengths as variables."""
    clauses: list[str] = []
    names: dict[tuple[int, int], str] = {}
    for k, (i, j) in enumerate(combinations(range(n), 2)):
        names[(i, j)] = names[(j, i)] = f"x{k}"
        clauses.extend((f"(declare-const x{k} Real)", f"(assert (> x{k} 0))"))

    def determinant(rows: Row, columns: Row) -> str:
        # Twice the Gram matrix, with the origin at label 0.
        if len(rows) == 1:
            i, j = rows[0], columns[0]
            return f"(- (+ {names[(0, i)]} {names[(0, j)]}) {names.get((i, j), '0')})"
        terms: list[str] = []
        for index, col in enumerate(columns):
            entry = determinant(rows[:1], (col,))
            minor = determinant(rows[1:], columns[:index] + columns[index + 1 :])
            product = f"(* {entry} {minor})"
            terms.append(f"(- {product})" if index % 2 else product)
        return _sum(terms)

    # The one-by-one minors are already positive by distinctness.
    for size in range(2, n):
        for subset in combinations(range(1, n), size):
            clauses.append(f"(assert (>= {determinant(subset, subset)} 0))")
    return clauses


@cache
def _geometry(n: int) -> str:
    """Allow all ranks up to n-1, fixing scale by the first length."""
    if n < 3:
        raise ValueError("Need at least three Entities")
    clauses = ["(set-logic QF_NRA)"]
    if n <= 5:
        return "\n".join([*clauses, *_gram(n), "(assert (= x0 1))"])
    # Triangular coordinates avoid expanding increasingly large determinants.
    for i in range(n):
        clauses.extend(f"(declare-const y{i}_{j} Real)" for j in range(i))
    for k, (i, j) in enumerate(combinations(range(n), 2)):
        parts = [f"(- y{j}_{r} y{i}_{r})" if r < i else f"y{j}_{r}" for r in range(j)]
        length = _sum([f"(* {a} {a})" for a in parts])
        clauses.extend((f"(define-fun x{k} () Real {length})", f"(assert (> x{k} 0))"))
    clauses.append("(assert (= x0 1))")
    return "\n".join(clauses)


@cache
def _test(n: int, fact: Fact) -> str:
    q, sign = fact
    if sign not in {-1, 0, 1}:
        raise ValueError("Use -1 for left, 0 for a tie or 1 for right")
    terms = []
    for i, k in enumerate(coefficients(n, q)):
        if k:
            t = f"(* {abs(k)} x{i})"
            terms.append(t if k > 0 else f"(- {t})")
    op = ("<", "=", ">")[sign + 1]
    return f"({op} {_sum(terms)} 0)"


def _solve(clauses: list[str], size: int = 0) -> frozenset[int] | None:
    """Return true Boolean indices in one model, or None for proven impossibility."""
    query = "\n".join([*clauses, "(check-sat)"])
    # Some Z3 4.16 builds abort inside NLSAT on a four-point Gram determinant.
    # A second variable order avoids that failure. Require a decision either way.
    for options in ((), ("nlsat.reorder=false",)):
        status, output, error = _run_z3(query, size, options)
        if status == "unsat":
            return None
        if status == "sat":
            values = re.findall(r"\(b(\d+) (true|false)\)", output)
            if len(values) == size:
                return frozenset(int(i) for i, value in values if value == "true")
    raise RuntimeError(f"Z3 did not decide the question. {status} {output} {error}")


def _run_z3(query: str, size: int, options: tuple[str, ...]) -> tuple[str, str, str]:
    with subprocess.Popen(
        ["z3", "-in", *options],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ) as proc:
        if proc.stdin is None or proc.stdout is None:
            raise RuntimeError("No pipe to Z3")
        print(query, file=proc.stdin, flush=True)
        status = proc.stdout.readline().strip()
        ask = ""
        if status == "sat" and size:
            names = " ".join(f"b{i}" for i in range(size))
            ask = f"(get-value ({names}))\n"
        output, error = proc.communicate(ask)
    return (status if not proc.returncode else "error", output, error)


def possible(n: int, known: tuple[Fact, ...], question: Question) -> frozenset[int]:
    """Find all possible answers. The empty set signals inconsistent knowledge."""
    base = [_geometry(n), *(f"(assert {_test(n, f)})" for f in known)]
    return frozenset(
        s
        for s in (-1, 0, 1)
        if _solve([*base, f"(assert {_test(n, (question, s))})"]) is not None
    )


def _choose(
    size: int, cuts: list[frozenset[int]], budget: int
) -> frozenset[int] | None:
    clauses = [f"(declare-const b{i} Bool)" for i in range(size)]
    for cut in cuts:
        names = " ".join(f"b{i}" for i in sorted(cut))
        clauses.append(f"(assert (or {names}))")
    names = " ".join(f"b{i}" for i in range(size))
    clauses.append(f"(assert ((_ at-most {budget}) {names}))")
    return _solve(clauses, size)


def minimum(
    points: tuple[Row, ...],
    menu: tuple[Question, ...],
    target: tuple[Question, ...],
    prior: tuple[Question, ...] = (),
) -> tuple[Fact, ...] | None:
    """Return a smallest description for an integer drawing, or None if impossible."""
    n = len(points)
    if any(not isinstance(x, int) for p in points for x in p):
        raise ValueError("Scale the drawing to integer coordinates first")
    distances = tuple(
        sum((x - y) ** 2 for x, y in zip(a, b, strict=True))
        for a, b in combinations(points, 2)
    )
    if not all(distances):
        raise ValueError("The individual positions must be distinct")

    def fact(q: Question) -> Fact:
        value = sum(a * b for a, b in zip(distances, coefficients(n, q), strict=True))
        return q, (value > 0) - (value < 0)

    if not target:
        return ()
    facts = tuple(map(fact, menu))
    goals = tuple(map(fact, target))
    known = tuple(map(fact, prior))

    def challenge(*, ties_only: bool) -> list[str]:
        def relevant(f: Fact) -> bool:
            return not ties_only or f[1] == 0

        required = " ".join(_test(n, f) for f in goals if relevant(f))
        clauses = [_geometry(n), f"(assert (not (and {required})))"]
        clauses.extend(f"(assert {_test(n, f)})" for f in known if relevant(f))
        for i, f in enumerate(facts):
            test = f"(not {_test(n, f)})" if relevant(f) else "false"
            clauses.append(f"(define-fun b{i} () Bool {test})")
        return clauses

    # A counterexample to a target tie can be mixed into the original
    # drawing in an arbitrarily small proportion. Strict answers survive.
    ties = challenge(ties_only=True) if any(f[1] == 0 for f in goals) else []
    base = challenge(ties_only=False)
    cuts: list[frozenset[int]] = []
    trial: frozenset[int] = frozenset()
    budget = 0
    while True:
        pin = [f"(assert (not b{i}))" for i in sorted(trial)]
        alternatives = _solve(ties + pin, len(facts)) if ties else None
        if alternatives is None:
            alternatives = _solve(base + pin, len(facts))
        if alternatives is None:
            return tuple(facts[i] for i in sorted(trial))
        if not alternatives:
            return None
        cuts.append(alternatives)
        while (picked := _choose(len(facts), cuts, budget)) is None:
            budget += 1
        trial = picked


if __name__ == "__main__":
    a, b, c, d = range(4)
    print(
        "Possible for B with 2AB = AC",
        sorted(possible(3, (((b, a, (a, c)), 0),), (a, b, c))),
    )
    line = ((0,), (1,), (2,), (3,))
    pool = (((a, c), b, (b, (a, c))), ((b, d), c, (c, (b, d))), *individual(4))
    print("Minimum for the equally spaced line", minimum(line, pool, ordering(4)))
