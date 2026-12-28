"""Certify F(3) = 25 by the five-label argument in three_decisions.md."""

from __future__ import annotations

from collections import defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = tuple[int, ...]
type Rows = tuple[Row, ...]
type Options = dict[Row, set[Row]]

LABELS = range(5)
SLOTS = range(3)
TARGETS = tuple(
    (a, b, c) for b in LABELS for a, c in combinations(LABELS, 2) if b not in {a, c}
)


def primitive(row: Row) -> Row:
    """Choose the same representative for all nonzero multiples."""
    if not any(row):
        return row
    divisor = gcd(*row)
    if next(x for x in row if x) < 0:
        divisor = -divisor
    return tuple(x // divisor for x in row)


def questions() -> Options:
    """Generate all judge and alternative triples directly from their marks."""
    marks = list(combinations_with_replacement(LABELS, 2))
    result: Options = defaultdict(set)
    for judge in marks:
        for left, right in combinations(marks, 2):
            if judge in {left, right} or len(set(judge + left + right)) < 3:
                continue
            u = primitive(tuple(left.count(i) - right.count(i) for i in LABELS))
            v = primitive(
                tuple(
                    2 * judge.count(i) - left.count(i) - right.count(i) for i in LABELS
                )
            )
            result[u].add(v)
    return result


def representatives(menu: Options) -> Iterator[Rows]:
    """Keep one representative per orbit of three alternative differences."""
    maps = [
        {u: primitive(tuple(u[i] for i in perm)) for u in menu}
        for perm in permutations(LABELS)
    ]
    seen: set[Rows] = set()
    for rows in combinations(sorted(menu), 3):
        if rows not in seen:
            seen.update(tuple(sorted(mapping[u] for u in rows)) for mapping in maps)
            if any(kernel(rows)):
                yield rows


def minor(a: Row, b: Row, c: Row) -> int:
    """Compute a 3 by 3 determinant."""
    x, y, z = a
    p, q, r = b
    u, v, w = c
    return x * (q * w - r * v) - y * (p * w - r * u) + z * (p * v - q * u)


@cache
def kernel(rows: Rows) -> Row:
    """Set label zero at zero and use signed minors to find the line."""
    return primitive(
        (
            0,
            *tuple(
                (-1) ** j * minor(*(u[1:j] + u[j + 1 :] for u in rows))
                for j in range(1, 5)
            ),
        )
    )


def change(rows: Rows, i: int, v: Row) -> Rows:
    """Replace one row of the selection."""
    return (*rows[:i], v, *rows[i + 1 :])


def dot(u: Row, t: Row) -> int:
    """Evaluate a factor on a line."""
    return sum(a * b for a, b in zip(u, t, strict=True))


class Evidence(NamedTuple):
    """Bits seen with both signs count as undecided."""

    positive: int
    negative: int

    def combine(self, other: Evidence) -> Evidence:
        """Accumulate witnesses."""
        return Evidence(self.positive | other.positive, self.negative | other.negative)

    def lost(self) -> int:
        """Count the questions that cannot be settled."""
        return (self.positive & self.negative).bit_count()


@cache
def observed(t: Row) -> Evidence:
    """Read the 30 individual questions from a scalar drawing."""
    pos = neg = 0
    for j, (a, b, c) in enumerate(TARGETS):
        value = (t[a] - t[b]) ** 2 - (t[c] - t[b]) ** 2
        if value > 0:
            pos |= 1 << j
        if value < 0:
            neg |= 1 << j
    return Evidence(pos, neg)


class Contact(NamedTuple):
    """An individual comparison with exactly one vanishing factor."""

    bit: int
    support: frozenset[int]
    other: Row


def contacts(t: Row, axes: Rows) -> list[Contact]:
    """Find the support of each vanishing factor in the selected basis."""
    result: list[Contact] = []
    for j, (a, b, c) in enumerate(TARGETS):
        d = tuple(int(i == a) - int(i == c) for i in LABELS)
        e = tuple(int(i == a) + int(i == c) - 2 * int(i == b) for i in LABELS)
        if dot(d, t):
            d, e = e, d
        if not dot(d, t) and dot(e, t):
            support = frozenset(i for i, y in enumerate(axes) if dot(d, y))
            result.append(Contact(1 << j, support, e))
    return result


class Face(NamedTuple):
    """Data shared by all completions of one row selection."""

    t: Row
    axes: Rows
    ties: list[Contact]

    def fails(self, active: frozenset[int], i: int, v: Row) -> Evidence:
        """Apply the two necessary conditions from the positive form."""
        mask = 0
        for bit, support, c in self.ties:
            if not support <= active:
                mask |= bit
            elif i in support:
                for j in active - support:
                    y = self.axes[j]
                    if dot(c, y) * dot(v, self.t) != dot(v, y) * dot(c, self.t):
                        mask |= bit
        return Evidence(mask, mask)


def face(rows: Rows) -> Face:
    """Construct axes dual up to nonzero scalar multiples."""
    t = kernel(rows)
    anchor = next(i for i in LABELS if t[i])
    unit = tuple(int(i == anchor) for i in LABELS)
    axes = tuple(kernel(change(rows, i, unit)) for i in SLOTS)
    if any(not dot(u, y) for u, y in zip(rows, axes, strict=True)):
        raise ValueError("Missing axis")
    return Face(t, axes, contacts(t, axes))


def groups(rows: Rows, menu: Options) -> Iterator[tuple[tuple[Row, Evidence], ...]]:
    """Group choices by the indices whose other factors do not vanish."""
    f = face(rows)
    base = observed(f.t)
    for flags in product((False, True), repeat=3):
        active = frozenset(i for i in SLOTS if flags[i])
        if not active:
            continue
        choices: list[list[tuple[Row, Evidence]]] = []
        for i, u in enumerate(rows):
            options: list[tuple[Row, Evidence]] = []
            for v in menu[u]:
                if bool(dot(v, f.t)) != flags[i]:
                    continue
                t = kernel(change(rows, i, v))
                if not any(t):
                    continue
                evidence = base.combine(observed(t)).combine(f.fails(active, i, v))
                if evidence.lost() < 5:
                    options.append((v, evidence))
            if not options:
                break
            choices.append(options)
        else:
            yield from product(*choices)


def check_switches(rows: Rows, other: Rows, found: Evidence) -> Evidence | None:
    """None indicates a dependent selection."""
    for selected in product(*zip(rows, other, strict=True)):
        t = kernel(selected)
        if not any(t):
            return None
        found = found.combine(observed(t))
    return found


def all_contacts(rows: Rows, other: Rows, found: Evidence) -> Evidence:
    """Repeat the certificate test using each line in turn."""
    for flags in product((False, True), repeat=3):
        selected = tuple(other[i] if flags[i] else rows[i] for i in SLOTS)
        remaining = tuple(rows[i] if flags[i] else other[i] for i in SLOTS)
        f = face(selected)
        active = frozenset(i for i in SLOTS if dot(remaining[i], f.t))
        for i, v in enumerate(remaining):
            found = found.combine(f.fails(active, i, v))
    return found


def main() -> None:
    """Exclude any set of three questions settling 26 or more answers."""
    menu = questions()
    independent = local = combined = survivors = 0
    for rows in representatives(menu):
        independent += 1
        for group in groups(rows, menu):
            local += 1
            found = Evidence(0, 0)
            for _, item in group:
                found = found.combine(item)
            if found.lost() >= 5:
                continue
            combined += 1
            other = tuple(v for v, _ in group)
            evidence = check_switches(rows, other, found)
            if evidence is None or evidence.lost() >= 5:
                continue
            survivors += 1
            final = all_contacts(rows, other, evidence)
            print(
                "Remaining factors",
                rows,
                other,
                "misses",
                evidence.lost(),
                final.lost(),
            )
            if final.lost() < 5:
                raise ValueError("Upper bound not certified", rows, other)
    print(len(menu), "first factors")
    print(independent, "independent selections up to relabeling")
    print(local, "completions after separate tests")
    print(combined, "after combining evidence")
    print(survivors, "after all line signs")
    print("No survivors after all contact tests")


if __name__ == "__main__":
    main()
