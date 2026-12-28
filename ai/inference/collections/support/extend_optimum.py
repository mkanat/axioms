"""Check the transitions in extend_optimum.md using exact integer arithmetic."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import cache, lru_cache
from itertools import combinations, combinations_with_replacement, product, repeat
from math import gcd, lcm, sumprod
from multiprocessing import get_context
from os import cpu_count
from pathlib import Path
from sys import argv
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from ai.inference.collections.support import simple_growth as growth
else:
    import simple_growth as growth

type Row = tuple[int, ...]
type Test = tuple[Row, Row]
type Family = tuple[Test, ...]
type Target = tuple[int, int, int]
type Edge = tuple[int, int, int]
type Point = tuple[int, int]
type Decision = tuple[str, str, str]


def dot(a: Row, b: Row) -> int:
    """Require exact integer dot products throughout the check."""
    x = sumprod(a, b)
    if not isinstance(x, int):
        raise TypeError("Expected an integer dot product")
    return x


def primitive(row: Row) -> Row:
    """Primitive representative with positive first nonzero coefficient."""
    d = gcd(*row)
    if not d:
        return row
    if next(x for x in row if x) < 0:
        d = -d
    return tuple(x // d for x in row)


def load(path: Path, k: int, max_losses: int | None = None) -> list[Family]:
    """Read the surviving pairs of factors from more_decisions.cpp."""
    records: list[Family] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or len(lines) % (k + 1):
        raise ValueError("Expected complete records")
    for i in range(0, len(lines), k + 1):
        tag, count = lines[i].split()
        if tag != "Residual" or not count.isdecimal():
            raise ValueError("Unexpected record header")
        if max_losses is not None and int(count) > max_losses:
            continue
        current: list[Test] = []
        for line in lines[i + 1 : i + k + 1]:
            left, right = line.split("|")
            a, b = (primitive(tuple(map(int, s.split()))) for s in (left, right))
            if len(a) != k + 2 or len(b) != k + 2 or sum(a) or sum(b):
                raise ValueError("Unexpected factor")
            current.append((min(a, b), max(a, b)))
        records.append(tuple(sorted(current)))
    return records


def label_count(family: Family) -> int:
    """Smallest number of tests in which any one label occurs."""
    return min(
        sum(bool(a[i] or b[i]) for a, b in family) for i in range(len(family) + 2)
    )


def one_at_a_time(family: Family) -> bool:
    """Test whether each i-test prefix can fit on i+2 labels in some order."""
    if not family:
        return True
    used = {i for a, b in family for i in range(len(a)) if a[i] or b[i]}
    if len(used) > len(family) + 2:
        return False
    return any(one_at_a_time(family[:i] + family[i + 1 :]) for i in range(len(family)))


def kernel(rows: tuple[Row, ...]) -> Row:
    """Set the first coordinate to zero and solve a system with one free variable."""
    a = [r[1:] for r in rows]
    n = len(a)
    pivot: list[int] = []
    for j in range(n + 1):
        i = len(pivot)
        p = next((t for t in range(i, n) if a[t][j]), None)
        if p is None:
            continue
        pivot.append(j)
        a[i], a[p] = a[p], a[i]
        v = a[i]
        for h, w in enumerate(a):
            if h != i and w[j]:
                a[h] = primitive(
                    tuple(v[j] * x - w[j] * y for x, y in zip(w, v, strict=True))
                )
    if len(pivot) != n:
        raise ValueError("Dependent selection")
    (free,) = set(range(n + 1)).difference(pivot)
    x = [0] * (n + 1)
    x[free] = 1
    for row, j in zip(a, pivot, strict=True):
        x = [v * row[j] for v in x]
        x[j] = -row[free] * (x[free] // row[j])
    return (0, *primitive(tuple(x)))


def lift(line: Row, factor: Row) -> Row:
    """Place the new label so that the given factor vanishes."""
    return (*(factor[-1] * x for x in line), -dot(factor[:-1], line))


@lru_cache(maxsize=1)
def questions(n: int) -> list[Test]:
    """Append label n to labels 0,...,n-1. Both factors must use it."""
    marks = {
        pair: tuple(pair.count(i) for i in range(n + 1))
        for pair in combinations_with_replacement(range(n + 1), 2)
    }
    result = []
    for q, r in combinations(marks, 2):
        if marks[q][n] == marks[r][n]:
            continue
        u = tuple(a - b for a, b in zip(marks[q], marks[r], strict=True))
        both = tuple(a + b for a, b in zip(marks[q], marks[r], strict=True))
        alternatives = {q, r}
        for p, row in marks.items():
            if 2 * row[n] == both[n] or p in alternatives or len(set(p + q + r)) < 3:
                continue
            v = tuple(2 * a - b for a, b in zip(row, both, strict=True))
            result.append((u, v))
    return result


@cache
def line_masks(t: Row, last: int) -> tuple[int, int]:
    """Strict signs for all judgments involving the new position last."""
    d = [(last - v) ** 2 for v in t]
    pos = neg = 0
    for i, j in combinations(range(len(t)), 2):
        old = (t[i] - t[j]) ** 2
        pos = (pos << 3) | (d[i] > old) | ((d[j] > old) << 1) | ((d[i] > d[j]) << 2)
        neg = (neg << 3) | (d[i] < old) | ((d[j] < old) << 1) | ((d[i] < d[j]) << 2)
    return pos, neg


def signs(lines: tuple[Row, ...], factor: Row, needed: int) -> tuple[int, int] | None:
    """Stop once enough comparisons have opposite strict signs on two lines."""
    positive = negative = 0
    row, divisor = factor[:-1], factor[-1]
    for t in lines:
        pos, neg = line_masks(t, -dot(row, t) // divisor)
        positive |= pos
        negative |= neg
        if (positive & negative).bit_count() >= needed:
            return None
    return positive, negative


def edges(family: Family, corners: tuple[Row, ...]) -> list[list[Edge]]:
    """For each parameter retain the endpoints and the mixed term of its test."""
    result = []
    for i, (a, b) in enumerate(family):
        bit = 1 << (len(family) - 1 - i)
        pairs = []
        for j, t in enumerate(corners):
            if not j & bit:
                value = dot(b, t) * dot(a, corners[j + bit])
                if value:
                    pairs.append((j, j + bit, value))
        result.append(pairs)
    return result


def undecided(
    target: Target, corners: tuple[Row, ...], groups: list[list[Edge]]
) -> bool:
    """Look for opposite signs or different ratios at tied corners."""
    i, j, k = target
    d = [t[i] - t[k] for t in corners]
    c = [t[i] + t[k] - 2 * t[j] for t in corners]
    f = [x * y for x, y in zip(d, c, strict=True)]
    if min(f) < 0 < max(f):
        return True
    if 0 not in f:
        return False
    for group in groups:
        # Different ratios yield opposite signs in two coordinates.
        num = den = 0
        for a, b, mixed in group:
            if f[a] and f[b]:
                continue
            p = d[a] * c[b] + d[b] * c[a]
            if p * den != num * mixed:
                return True
            num, den = p, mixed
    return False


def targets(n: int) -> list[Target]:
    """All individual judgments, with the judge in the middle."""
    return [
        (a, j, b)
        for j in range(n)
        for a, b in combinations(range(n), 2)
        if j not in {a, b}
    ]


def count_losses(
    family: Family,
    corners: tuple[Row, ...],
    tests: list[Target],
    stop: int | None = None,
) -> int:
    """Count witnessed losses, stopping at the required number if given."""
    groups = edges(family, corners)
    count = 0
    for t in tests:
        if undecided(t, corners, groups):
            count += 1
            if count == stop:
                break
    return count


def new_targets(lines: tuple[Row, ...], n: int) -> list[Target]:
    """Try the new judge comparing a previously tied pair first."""
    new = [t for t in targets(n + 1) if n in t]
    tied = {(a, b) for t in lines for a, b in combinations(range(n), 2) if t[a] == t[b]}
    new.sort(key=lambda t: (t[0], t[2]) not in tied)
    return new


def check_extensions(
    family: Family, max_losses: int
) -> tuple[int, int, int, list[Family]]:
    """Keep extensions within the given total number of witnessed losses."""
    corners = tuple(kernel(rows) for rows in product(*family))
    n = len(family) + 2
    old = count_losses(family, corners, targets(n))
    if old > max_losses:
        return old, 0, 0, []
    tests = questions(n)
    scale = lcm(*(factor[-1] for test in tests for factor in test))
    lines = tuple(tuple(scale * x for x in t) for t in dict.fromkeys(corners))
    return old, *test_additions(family, corners, lines, tests, max_losses + 1 - old)


def test_additions(
    family: Family,
    corners: tuple[Row, ...],
    lines: tuple[Row, ...],
    menu: list[Test],
    needed: int,
) -> tuple[int, int, list[Family]]:
    """Reuse masks for every factor giving the same new coordinate on a line."""
    keep: list[Family] = []
    line_masks.cache_clear()
    new = new_targets(lines, len(family) + 2)
    padded = tuple(((*a, 0), (*b, 0)) for a, b in family)

    @cache
    def masks(row: Row) -> tuple[int, int] | None:
        return signs(lines, row, needed)

    direct = contact = 0
    for u, v in menu:
        a = masks(u)
        if a is None:
            direct += 1
            continue
        b = masks(v)
        if b is None or ((a[0] | b[0]) & (a[1] | b[1])).bit_count() >= needed:
            direct += 1
            continue
        enlarged = tuple(lift(t, row) for t in corners for row in (u, v))
        extended = (*padded, (u, v))
        lost = count_losses(extended, enlarged, new, needed)
        if lost >= needed:
            contact += 1
        elif lost == needed - 1:
            keep.append(extended)
        else:
            raise ValueError("Found an extension with fewer losses than expected")
    return direct, contact, keep


# A key XYZ means that Y is farther from X than from Z. The first weight
# multiplies that comparison, the rest multiply the supplied tests in order.
FIRST: dict[int, dict[str, Row]] = {
    1: {
        "BCA": (1, 2),
        "CBA": (1, 1),
    },
    2: {
        "ADB": (1, 2, 1),
        "CDA": (1, 2, 3),
        "DAB": (1, 3, 2),
        "DAC": (1, 2, 1),
        "DCB": (1, 4, 3),
    },
    3: {
        "AEB": (1, 5, 2, 1),
        "BED": (1, 4, 3, 1),
        "CEA": (1, 4, 4, 4),
        "EAD": (1, 12, 6, 4),
        "EBC": (2, 6, 6, 3),
        "ECD": (1, 14, 8, 6),
        "EDB": (1, 3, 1, 2),
    },
    4: {
        "AFC": (1, 4, 4, 3, 3),
        "BFA": (1, 8, 2, 2, 2),
        "DFB": (1, 10, 7, 2, 2),
        "EFD": (1, 28, 14, 10, 6),
        "FBE": (1, 21, 9, 7, 7),
        "FCD": (1, 4, 2, 2, 2),
        "FEC": (1, 52, 25, 16, 14),
    },
    5: {
        "AGB": (1, 13, 3, 3, 2, 1),
        "BGD": (1, 11, 8, 3, 2, 5),
        "CGB": (1, 22, 11, 8, 7, 3),
        "DGE": (1, 22, 11, 9, 5, 6),
        "FEG": (1, 13, 6, 10, 2, 7),
        "FGA": (1, 95, 50, 34, 30, 22),
        "FGC": (1, 86, 42, 28, 25, 20),
        "GDF": (1, 12, 5, 8, 2, 6),
        "GEC": (2, 17, 7, 3, 12, 9),
        "GFE": (1, 119, 59, 39, 35, 28),
    },
    6: {
        "AHF": (1, 91, 46, 30, 25, 23, 20),
        "BHA": (1, 22, 5, 4, 3, 2, 3),
        "BHC": (1, 35, 14, 10, 9, 5, 9),
        "CHF": (2, 151, 72, 47, 39, 37, 26),
        "DHB": (1, 21, 14, 4, 4, 9, 3),
        "EHD": (1, 51, 24, 22, 9, 12, 8),
        "GFH": (1, 63, 31, 21, 18, 14, 14),
        "GHE": (1, 209, 100, 61, 51, 54, 40),
        "HAG": (1, 98, 52, 34, 28, 24, 24),
        "HCG": (1, 59, 29, 19, 17, 13, 14),
        "HFE": (3, 46, 19, 8, 6, 26, 31),
        "HGF": (1, 319, 152, 95, 73, 81, 62),
    },
    7: {
        "AIB": (1, 34, 8, 5, 5, 2, 5, 2),
        "BID": (1, 29, 18, 6, 5, 10, 4, 10),
        "CIB": (1, 56, 23, 16, 15, 6, 14, 6),
        "DIE": (2, 127, 58, 59, 23, 24, 20, 23),
        "EIG": (1, 168, 79, 52, 45, 36, 33, 29),
        "FIA": (2, 380, 189, 129, 109, 74, 80, 71),
        "FIC": (1, 161, 75, 54, 46, 31, 27, 30),
        "HGI": (1, 230, 108, 80, 57, 48, 42, 42),
        "HIF": (1, 538, 253, 167, 128, 109, 109, 98),
        "IEH": (1, 86, 40, 22, 35, 23, 16, 21),
        "IGF": (1, 24, 10, 4, 3, 1, 18, 14),
        "IHG": (1, 800, 376, 240, 192, 159, 160, 150),
    },
    8: {
        "AJF": (1, 230, 104, 61, 52, 41, 41, 39, 41),
        "BJA": (1, 59, 11, 8, 7, 3, 6, 3, 6),
        "BJC": (1, 75, 28, 19, 17, 7, 16, 7, 16),
        "CJF": (1, 203, 92, 67, 57, 37, 27, 35, 26),
        "DJB": (2, 87, 49, 16, 13, 26, 12, 25, 12),
        "EJD": (1, 116, 51, 54, 17, 21, 14, 20, 14),
        "FJH": (1, 420, 178, 101, 80, 75, 71, 70, 67),
        "GJE": (1, 379, 160, 90, 76, 69, 62, 62, 61),
        "IHJ": (1, 623, 263, 150, 121, 110, 102, 104, 98),
        "IJG": (1, 1262, 535, 301, 245, 222, 209, 212, 202),
        "JFI": (1, 268, 114, 64, 49, 48, 47, 44, 45),
        "JHG": (1, 40, 15, 6, 4, 2, 3, 23, 30),
        "JIH": (1, 1874, 794, 449, 363, 331, 309, 313, 302),
    },
}

SECOND: dict[int, dict[str, Row]] = {
    6: {
        "ADB": (1, 2, 1, 0, 0, 0, 0),
        "AEB": (1, 5, 1, 1, 0, 0, 0),
        "AFC": (1, 8, 5, 4, 3, 3, 3),
        "AGC": (1, 12, 8, 5, 5, 4, 4),
        "AHC": (1, 16, 11, 7, 6, 6, 6),
        "BCA": (1, 2, 0, 0, 0, 0, 0),
        "BED": (1, 3, 3, 1, 0, 0, 0),
        "BFA": (2, 27, 6, 4, 3, 3, 3),
        "BFH": (2, 28, 8, 5, 4, 3, 18),
        "BGA": (1, 20, 4, 3, 2, 2, 2),
        "BHA": (1, 26, 5, 4, 3, 3, 3),
        "CBA": (1, 1, 0, 0, 0, 0, 0),
        "CDA": (2, 4, 3, 1, 1, 1, 1),
        "CEA": (1, 4, 3, 2, 1, 1, 1),
        "CFG": (1, 29, 16, 8, 4, 6, 6),
        "CGH": (1, 92, 48, 26, 21, 12, 13),
        "CHF": (1, 147, 77, 42, 26, 25, 21),
        "DAB": (1, 2, 1, 0, 0, 0, 0),
        "DAC": (1, 2, 1, 0, 0, 0, 0),
        "DCB": (1, 3, 2, 0, 0, 0, 0),
        "DFB": (2, 30, 21, 5, 4, 4, 4),
        "DGB": (1, 21, 15, 4, 3, 3, 2),
        "DHB": (2, 55, 39, 9, 7, 7, 6),
        "EAD": (3, 25, 12, 8, 2, 2, 2),
        "EBC": (2, 6, 6, 3, 0, 0, 0),
        "ECD": (1, 11, 5, 4, 1, 1, 1),
        "EDB": (1, 2, 1, 1, 0, 0, 0),
        "EFD": (2, 71, 36, 26, 9, 9, 9),
        "EGD": (1, 48, 24, 18, 7, 6, 6),
        "EHD": (1, 61, 31, 23, 8, 8, 7),
        "FCE": (1, 12, 6, 3, 3, 3, 3),
        "FHG": (1, 40, 20, 11, 8, 6, 5),
        "GAF": (1, 69, 36, 20, 16, 10, 9),
        "GBF": (1, 75, 37, 21, 17, 10, 10),
        "GCF": (1, 63, 32, 18, 14, 8, 8),
        "GDF": (1, 81, 41, 22, 18, 11, 11),
        "GEF": (1, 94, 48, 26, 20, 12, 12),
        "HAG": (1, 97, 50, 27, 15, 20, 13),
        "HBG": (1, 102, 51, 28, 16, 21, 13),
        "HCG": (1, 90, 46, 25, 13, 19, 11),
        "HDG": (1, 108, 56, 29, 16, 22, 14),
        "HEG": (1, 121, 62, 34, 17, 24, 15),
        "HFG": (1, 40, 20, 11, 6, 8, 5),
    },
    7: {
        "AIB": (1, 30, 6, 4, 3, 3, 3, 2),
        "BID": (1, 25, 17, 5, 3, 3, 3, 11),
        "CIB": (1, 50, 19, 13, 10, 10, 10, 6),
        "DIE": (1, 53, 24, 23, 7, 7, 6, 12),
        "FIA": (1, 310, 150, 101, 59, 58, 52, 70),
        "FIC": (1, 274, 133, 89, 50, 50, 44, 60),
        "GIF": (1, 180, 86, 57, 44, 25, 23, 41),
        "HEI": (1, 31, 12, 21, 3, 3, 3, 17),
        "HIG": (1, 203, 97, 65, 30, 48, 26, 46),
        "IDH": (2, 58, 23, 40, 6, 6, 5, 33),
        "IEG": (1, 26, 10, 4, 3, 18, 2, 16),
        "IHE": (1, 775, 365, 236, 140, 138, 109, 182),
    },
    8: {
        "AJB": (2, 88, 17, 11, 8, 8, 8, 6, 8),
        "BJD": (1, 43, 31, 8, 5, 5, 4, 17, 4),
        "CJB": (1, 72, 26, 16, 13, 13, 12, 9, 12),
        "DJE": (1, 91, 42, 40, 11, 11, 9, 20, 8),
        "EIJ": (2, 54, 20, 9, 5, 5, 3, 33, 37),
        "FJA": (1, 458, 221, 146, 82, 82, 69, 96, 47),
        "FJC": (1, 400, 193, 126, 69, 69, 59, 79, 35),
        "GJF": (1, 259, 121, 80, 60, 32, 27, 56, 25),
        "HJG": (1, 281, 132, 87, 36, 64, 29, 61, 27),
        "JAI": (1, 602, 287, 187, 102, 101, 70, 127, 61),
        "JBI": (1, 583, 282, 184, 99, 99, 68, 125, 60),
        "JCI": (1, 618, 296, 193, 106, 106, 73, 130, 65),
        "JDI": (1, 565, 269, 180, 97, 97, 66, 119, 58),
        "JEH": (1, 446, 214, 133, 83, 83, 55, 95, 47),
        "JFI": (1, 772, 369, 242, 133, 132, 94, 162, 79),
        "JGI": (1, 854, 408, 268, 152, 143, 102, 179, 87),
        "JHI": (1, 936, 447, 294, 162, 162, 110, 196, 95),
    },
}


def matrix(labels: str, judge: str, first: str, second: str) -> tuple[Row, ...]:
    """Squared distance to first minus squared distance to second, with C at zero."""
    a = [judge.count(i) - first.count(i) for i in labels[1:]]
    b = [judge.count(i) - second.count(i) for i in labels[1:]]
    return tuple(
        tuple(x * r - y * s for r, s in zip(a, b, strict=True))
        for x, y in zip(a, b, strict=True)
    )


def verify_weights(weights: Row, forms: list[tuple[Row, ...]]) -> None:
    """Check a nonnegative combination by integer elimination."""
    if weights[0] <= 0 or min(weights) < 0 or max(weights[1:]) == 0:
        raise ValueError("Incorrect multipliers")
    n = len(forms[0])
    m = [
        [
            sum(w * f[i][j] for w, f in zip(weights, forms, strict=True))
            for j in range(n)
        ]
        for i in range(n)
    ]
    while m:
        p = m[0][0]
        if not any(m[0]):
            m = [row[1:] for row in m[1:]]
            continue
        if p <= 0:
            raise ValueError("Indefinite matrix")
        m = [
            [p * v - row[0] * h for v, h in zip(row[1:], m[0][1:], strict=True)]
            for row in m[1:]
        ]


def pair(a: str, b: str) -> str:
    """Unordered endpoints of a distance."""
    return a + b if a < b else b + a


def check_line(names: str, positions: Row, decisions: tuple[Decision, ...]) -> None:
    """Verify that all supplied decisions hold on the example line."""
    x: dict[str, int] = dict(zip(names, positions, strict=True))
    if len(set(positions)) != len(positions):
        raise ValueError("Coincident labels")
    for p, q, r in decisions:
        if len(set(p + q + r)) < 3 or len({p, q, r}) != 3:
            raise ValueError("Invalid question")
        judge = x[p[0]] + x[p[1]]
        if abs(judge - x[q[0]] - x[q[1]]) >= abs(judge - x[r[0]] - x[r[1]]):
            raise ValueError("False answer in example")


def check_sequence(
    decisions: tuple[Decision, ...],
    positions: Row,
    certificates: dict[int, dict[str, Row]],
) -> list[int]:
    """Prove comparisons by integer certificates and transitivity of lengths."""
    names = "CABDEFGHIJ"[: len(decisions) + 2]
    check_line(names, positions, decisions)
    shorter: dict[str, set[str]] = {
        pair(a, b): set() for a, b in combinations(names, 2)
    }
    result = []
    for k, proof in certificates.items():
        labels = names[: k + 2]
        if set("".join("".join(q) for q in decisions[:k])) != set(labels):
            raise ValueError("Wrong labels at this step")
        supplied = [matrix(labels, *q) for q in decisions[:k]]
        for (a, b, c), weights in proof.items():
            if len({a, b, c}) != 3 or not {a, b, c} <= set(labels):
                raise ValueError("Invalid target")
            verify_weights(weights, [matrix(labels, b, a, c), *supplied])
            shorter[pair(a, b)].add(pair(b, c))
        for middle, tail in shorter.items():
            for ends in shorter.values():
                if middle in ends:
                    ends.update(tail)
        if any(key in s for key, s in shorter.items()):
            raise ValueError("Cycle of strict comparisons")
        missing = {
            a + b + c
            for b in labels
            for a, c in combinations(labels, 2)
            if b not in {a, c}
            and pair(a, b) not in shorter[pair(b, c)]
            and pair(b, c) not in shorter[pair(a, b)]
        }
        if k >= 5 and k - 1 in certificates:
            newest = labels[-1]
            if {t for t in missing if newest in t} != {"C" + newest + "A"}:
                raise ValueError("Unexpected question left open at the new label")
        result.append(k * (k + 1) * (k + 2) // 2 - len(missing))
    return result


def check_drawings(first: tuple[Decision, ...]) -> None:
    """Extend the two planar examples through Z and check every open question."""
    labels = "CABDEFGHIJKLMNOPQRSTUVWXYZ"
    rules = list(first[:4])
    for i in range(6, len(labels)):
        t, s = "CA" if i % 2 else "DB"
        old = labels[i - 2]
        rules.append((t + old, labels[i - 1 : i + 1], s + old))
    if tuple(rules[: len(first)]) != first:
        raise ValueError("Recurrence disagrees with the first sequence")

    def differences(b: int, sign: int, shift: int) -> list[int]:
        d = (10, 2 * b + sign)
        y = [(20, 4 * b + 3 * sign), (20, 4 * b + 4 * sign)]
        points: list[Point] = [(0, 0), (3, 0), (5, b), d, y[0], (-20, -y[1][1])]
        for i in range(2, len(labels) - 4):
            u, v = y[-2], y[-1]
            p, q = (0, 0) if i % 2 else d
            x = u[0] + v[0] + p - (shift if i == 2 else 0)
            z = u[1] + v[1] + q
            y.append((x, z))
            points.append((-x, -z) if i % 2 else (x, z))
        if len(set(points)) != len(labels):
            raise ValueError("Coincident labels in planar example")
        drawing: dict[str, Point] = dict(zip(labels, points, strict=True))

        def distance(p: str, q: str) -> int:
            a, b = drawing[p[0]], drawing[p[1]]
            c, d = drawing[q[0]], drawing[q[1]]
            return (a[0] + b[0] - c[0] - d[0]) ** 2 + (a[1] + b[1] - c[1] - d[1]) ** 2

        if any(distance(p, q) >= distance(p, r) for p, q, r in rules):
            raise ValueError("Incorrect decision in planar example")
        questions: list[str] = ["CAB", "CBD", "ABD", "CDE", "ADE", "ECF", "EAF"]
        questions.extend("C" + judge + "A" for judge in labels[6:])
        return [
            (distance(b + b, c + c) - distance(b + b, a + a)) // 4
            for a, b, c in questions
        ]

    left = differences(0, 1, 0)
    right = differences(81, -1, 80)
    if left[:7] != [-5, 1, 22, 3, 54, 7, 247] or right[:7] != [
        6556,
        -161,
        -140,
        -321,
        -270,
        -641,
        -401,
    ]:
        raise ValueError("Incorrect squared distances")
    if any(a * b >= 0 for a, b in zip(left, right, strict=True)):
        raise ValueError("Expected opposite signs for every open question")


def check_examples() -> None:
    """Test the two sequences, giving the counts at all claimed stopping places."""
    beginning = (("AA", "BC", "AB"), ("CD", "BB", "AD"), ("CE", "DD", "AE"))
    first = (
        *beginning,
        ("CC", "EF", "AC"),
        ("DE", "FG", "BE"),
        ("CF", "GH", "AF"),
        ("DG", "HI", "BG"),
        ("CH", "IJ", "AH"),
    )
    second = (
        *beginning,
        ("CF", "EG", "AF"),
        ("CG", "EH", "AG"),
        ("CH", "FF", "AH"),
        ("DE", "HI", "BE"),
        ("CI", "HJ", "AI"),
    )
    a = check_sequence(first, (0, 1, 2, 4, 8, -8, 20, -28, 52, -80), FIRST)
    b = check_sequence(second, (0, 1, 2, 4, 8, -16, -24, -32, 44, 76), SECOND)
    check_drawings(first)
    if a != [2, 9, 25, 53, 97, 159, 242, 349] or b != [160, 243, 350]:
        raise ValueError("Wrong number of judgments")
    print("First sequence", *a)
    print("Second sequence", *b)


def check_eleven() -> None:
    """Introduce one Entity at a time and leave eleven questions open forever."""
    rules = [
        *growth.decisions(5)[:4],
        ("CG", "FF", "AG"),
        ("CH", "FG", "AH"),
        ("AD", "HI", "BB"),
        ("AI", "GJ", "CI"),
        ("AH", "JK", "CH"),
        ("CL", "GK", "AL"),
        ("AJ", "LM", "CJ"),
        ("CM", "KN", "AM"),
        ("CN", "EO", "AN"),
        ("AP", "MO", "CP"),
        ("CQ", "NP", "AQ"),
        ("AR", "JQ", "CR"),
        ("CS", "PR", "AS"),
        ("CT", "QS", "AT"),
    ]
    names = growth.LABELS[: len(rules) + 2 + 8]  # Continue through x_10.
    for i in range(len(rules) + 2, len(names)):
        z = names[i]
        rules.append(("A" + z, names[i - 3] + names[i - 1], "C" + z))
    for i, rule in enumerate(rules[1:], start=3):
        if (
            not set("".join(rule)) <= set(names[: i + 1])
            or len({p.count(names[i]) for p in rule}) == 1
        ):
            raise ValueError("Expected one new Entity per step")
    points = growth.solve(rules)
    missing = set(growth.unresolved(points))
    # The norm estimates treat the error at I as independent of earlier
    # errors. Use the original squared distances for the remaining proofs.
    extra = {
        "ICG": (1, 121, 61, 40, 22, 8, 17, 46),
        "HAI": (2, 122, 61, 16, 11, 9, 9, 60),
        "IDH": (1, 59, 30, 7, 5, 4, 4, 28),
        "CIJ": (1, 120, 61, 40, 22, 8, 17, 47, 15),
        "AIJ": (1, 162, 83, 55, 31, 15, 23, 60, 20),
        "LHI": (1, 216, 108, 54, 27, 27, 27, 102, 27, 27, 27),
        "LIM": (1, 563, 283, 184, 97, 26, 79, 242, 72, 21, 21, 73),
        "MIK": (1, 816, 412, 193, 104, 84, 66, 324, 75, 28, 73, 73),
    }
    for t, weights in extra.items():
        k = len(weights) - 1
        labels = names[: k + 2]
        a, b, c = t
        if not set(t) <= set(labels):
            raise ValueError("Unexpected certificate labels")
        supplied = [matrix(labels, *q) for q in rules[:k]]
        verify_weights(weights, [matrix(labels, b, a, c), *supplied])
        missing.remove(t if t in missing else t[::-1])
    questions_left = [
        "CAB",
        "CBD",
        "ABD",
        "CDE",
        "ADE",
        "CEF",
        "AEF",
        "CFG",
        "AFG",
        "FGH",
        "HBI",
    ]
    if missing != set(questions_left):
        raise ValueError("Expected eleven open questions")
    first, second = [
        growth.example_differences(
            points, rules, questions_left, (5, 3), (t, 0, -1, -1, -1, -1)
        )
        for t in (0, 16)
    ]
    if first != [-5, 1, 22, 3, 54, 7, 118, 15, 246, -15, -724]:
        raise ValueError("Incorrect first drawing")
    if second != [251, -31, -10, -61, -10, -121, -10, -241, -10, 241, 12]:
        raise ValueError("Incorrect second drawing")
    if any(a * b >= 0 for a, b in zip(first, second, strict=True)):
        raise ValueError("Expected opposite signs for all eleven questions")
    growth.verify_extension(points, sequential=True)
    print("Open from seven decisions onward", *questions_left)


def check_steps(
    pool: ProcessPoolExecutor,
    families: list[Family],
    max_losses: int,
    expected: list[tuple[dict[int, int], int, int, int, int]],
) -> None:
    """Check successive additions until all lists have been excluded."""
    for row in expected:
        n = len(families[0]) + 2
        totals = list(pool.map(check_extensions, families, repeat(max_losses)))
        old = Counter(result[0] for result in totals)
        direct = sum(result[1] for result in totals)
        contact = sum(result[2] for result in totals)
        families = [f for result in totals for f in result[3]]
        actual = (dict(old), len(questions(n)), direct, contact, len(families))
        if actual != row:
            raise ValueError(f"Unexpected counts at {n - 1} decisions: {actual}")
        print(n - 1, *actual)
    if families:
        raise ValueError("Unresolved extensions")


def example(order: str) -> Family:
    """Express the known construction in the order of its normalized center."""
    rows = []
    for p, q, r in growth.decisions(len(order) - 2):
        a = primitive(tuple(q.count(z) - r.count(z) for z in order))
        b = primitive(tuple(2 * p.count(z) - q.count(z) - r.count(z) for z in order))
        rows.append((min(a, b), max(a, b)))
    return tuple(sorted(rows))


def check_seven(pool: ProcessPoolExecutor, path: Path) -> None:
    """Extend seven unrestricted or sequential decisions by one Entity at a time."""
    seven = load(path, 7, max_losses=9)
    unique = set(seven)
    if len(seven) != 8 or len(unique) != 4 or example("EDBACFGHI") not in unique:
        raise ValueError("Check the seven-decision output")
    if any(map(one_at_a_time, unique)):
        raise ValueError("An optimal seven might introduce one label at a time")
    print("Keeping seven unrestricted optimal decisions")
    totals = list(pool.map(check_extensions, unique, repeat(9)))
    counts = Counter((old, direct, contact) for old, direct, contact, _ in totals)
    if any(result[3] for result in totals) or counts != {
        (9, 23850, 54): 1,
        (9, 23900, 4): 3,
    }:
        raise ValueError("Unexpected extension counts")
    for row, multiplicity in sorted(counts.items()):
        print(multiplicity, *row)
    records = load(path, 7)
    families = sorted(set(records))
    sequential = [f for f in families if one_at_a_time(f)]
    if (len(records), len(families), len(sequential)) != (76, 39, 8):
        raise ValueError("Expected the seven-decision output with limit 11")
    print("Keeping seven optimal decisions under the one-at-a-time rule")
    check_steps(
        pool,
        sequential,
        11,
        [
            ({10: 8}, 23904, 190270, 912, 50),
            ({11: 50}, 38790, 1937426, 2074, 0),
        ],
    )
    print("Allowing any seven initial decisions on nine labels")
    check_steps(
        pool,
        families,
        10,
        [
            ({9: 4, 10: 33, 12: 2}, 23904, 883572, 825, 51),
            ({10: 51}, 38790, 1976543, 1743, 4),
            ({10: 4}, 60280, 241043, 75, 2),
            ({10: 2}, 90354, 180680, 28, 0),
        ],
    )


def check_eight(pool: ProcessPoolExecutor, path: Path) -> None:
    """No ninth decision can retain an optimal eight with just one new loss."""
    records = load(path, 8)
    families = sorted(set(records))
    if len(records) != 8 or len(families) != 4 or example("FEDBACGHIJ") not in families:
        raise ValueError("Expected the eight-decision output with limit 10")
    print("Keeping eight unrestricted optimal decisions")
    check_steps(pool, families, 10, [({9: 4}, 38790, 154979, 181, 0)])


def main() -> None:
    """Verify the examples and optionally test the exhaustive outputs."""
    if len(argv) not in {1, 3, 4}:
        raise SystemExit(
            "Usage: extend_optimum.py [SIX_OUTPUT SEVEN_OUTPUT [EIGHT_OUTPUT]]"
        )
    check_examples()
    check_eleven()
    if len(argv) == 1:
        return
    six = load(Path(argv[1]), 6)
    if (
        len(six) != 2
        or min(map(label_count, six)) < 2
        or example("EDBACFGH") not in six
    ):
        raise ValueError("Check the six-decision output")
    print("Six decisions, minimum occurrences per label", min(map(label_count, six)))
    # Each worker reuses the current menu across independent families.
    # Direct spawning avoids needing a local socket for a fork server.
    with ProcessPoolExecutor(
        max_workers=min(8, cpu_count() or 1), mp_context=get_context("spawn")
    ) as pool:
        check_seven(pool, Path(argv[2]))
        if len(argv) == 4:
            check_eight(pool, Path(argv[3]))


if __name__ == "__main__":
    main()
