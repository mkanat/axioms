"""Recover a vector of NP answers from the threshold inputs of section 14.

The feature supplier is a hypothesis. It never hands over the weights.
Only the final binary search uses a yes/no oracle.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

type Row = tuple[int, ...]
type Features = Callable[[int, int], Row]
type Labels = tuple[int, ...]
type Filter = Callable[[Sequence[Row], Labels], tuple[bool, ...]]


def compress(prefixes: Labels, bits: int) -> tuple[Labels, Labels]:
    """Assign distinct r-bit labels using a linear map on the candidate set."""
    size = 1 << (len(prefixes) ** 2).bit_length()
    labels = [0] * len(prefixes)
    columns = []
    for i in range(bits):
        bad = {x ^ y for x in labels for y in labels}
        c = next(z for z in range(size) if z not in bad)
        columns.append(c)
        for j, a in enumerate(prefixes):
            if a >> i & 1:
                labels[j] ^= c
    if len(set(labels)) != len(labels):
        raise ArithmeticError("The linear map lost a distinction")
    masks = tuple(
        sum(((z & c).bit_count() & 1) << i for i, c in enumerate(columns))
        for z in range(size)
    )
    return tuple(labels), masks


def _dot(row: Row) -> str:
    terms = []
    for i, x in enumerate(row):
        if x:
            coeff = str(x) if x > 0 else f"(- {-x})"
            terms.append(f"(* {coeff} w{i})")
    return f"(+ 0 {' '.join(terms)})" if terms else "0"


def feasible(rows: Sequence[Row], labels: Labels) -> tuple[bool, ...]:
    """Check each strict system with Z3. Use different weights for each candidate."""
    d = len(rows[0])
    text = ["(set-logic QF_LRA)"]
    text.extend(f"(declare-const w{i} Real)" for i in range(d))
    for label in labels:
        text.append("(push)")
        for z, row in enumerate(rows):
            if len(row) != d:
                raise ValueError("Inconsistent threshold dimension")
            op = ">" if (z & label).bit_count() & 1 else "<"
            text.append(f"(assert ({op} {_dot(row)} 0))")
        text.extend(("(check-sat)", "(pop)"))
    run = subprocess.run(
        ["z3", "-in", "-smt2", "-T:15", "-memory:224"],
        input="\n".join(text) + "\n",
        timeout=20,
        text=True,
        capture_output=True,
        check=True,
    )
    lines = run.stdout.splitlines()
    if len(lines) != len(labels) or any(s not in {"sat", "unsat"} for s in lines):
        raise RuntimeError(f"Feasibility check failed {run.stderr[-400:]}")
    out = tuple(s == "sat" for s in lines)
    if sum(out) > d**2:
        raise ArithmeticError("Too many columns passed Forster's bound")
    return out


def energy(weight_bound: int, row_bound: int) -> Filter:
    """Use integer dot products with bounds on squared Euclidean norms."""

    def test(rows: Sequence[Row], labels: Labels) -> tuple[bool, ...]:
        columns = list(zip(*rows, strict=True))
        if any(sum(v * v for v in r) > row_bound for r in rows):
            raise ValueError("Row exceeds its norm bound")

        def power(label: int) -> int:
            signs = [1 if (label & z).bit_count() & 1 else -1 for z in range(len(rows))]
            return sum(
                sum(a * b for a, b in zip(c, signs, strict=True)) ** 2 for c in columns
            )

        values = [power(v) for v in labels]
        if sum(values) > len(rows) ** 2 * row_bound:
            raise ArithmeticError("Projection exceeds total energy")
        out = tuple(weight_bound * v >= len(rows) ** 2 for v in values)
        if sum(out) > weight_bound * row_bound:
            raise ArithmeticError("Too many columns passed the norm bound")
        return out

    return test


def shortlist(m: int, k: int, features: Features, test: Filter) -> Labels:
    """Extend prefixes and prune them at the fixed putative count k."""
    current = (0,)
    for i in range(m):
        extended = current + tuple(x | 1 << i for x in current)
        labels, masks = compress(extended, i + 1)
        keep = test([features(k, mask) for mask in masks], labels)
        current = tuple(x for x, ok in zip(extended, keep, strict=True) if ok)
        if not current:
            break
    return current


def census(m: int, features: Features, test: Filter = feasible) -> Labels:
    """Try every count without querying which indices really have witnesses."""
    union: set[int] = set()
    for k in range(m + 1):
        union.update(shortlist(m, k, features, test))
    return tuple(sorted(union))


@dataclass(frozen=True)
class Reply:
    """Recovered set of yes indices and the number of binary comparisons."""

    answer: int
    calls: int


def recover(m: int, candidates: Labels, oracle: Callable[[Labels], bool]) -> Reply:
    """Ask whether some set in the offered list has only yes answers."""
    size = len(candidates)
    if not size:
        raise ValueError("The list cannot be empty under the theorem's hypothesis")
    codes = {b.bit_count() * size + i: b for i, b in enumerate(candidates)}
    calls = ((m + 1) * size - 1).bit_length()
    v = 0
    for i in reversed(range(calls)):
        cut = v + (1 << i)
        if oracle(tuple(b for code, b in codes.items() if code >= cut)):
            v = cut
    if v not in codes:
        raise ValueError("The computed index is missing")
    return Reply(codes[v], calls)
