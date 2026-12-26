"""Try both ordered list algorithms against known tables and full enumeration."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from itertools import pairwise, product
from math import comb, prod

from .check import equal, require

type Key = tuple[int, int]
type Table = frozenset[Key]
type Run = Callable[[int, Table], tuple[bool, Table]]
type Schedule = tuple[int, ...]


def score(schedule: Schedule) -> int:
    """Count the digit positions accessible in this schedule."""
    return prod(p + 1 for p in schedule) - 1


def encode(x: int, b: int, width: int) -> Table:
    """Build a table from digits of x. Do not inspect any cut."""
    keys: set[Key] = set()
    for j in range(width):
        x, digit = divmod(x, b)
        values = range(digit, b) if j % 2 else range(digit + 1)
        keys.update((j, b * x + v) for v in values)
    return frozenset(keys)


def digit_program(schedule: Schedule, b: int) -> Run:
    """Find the boundary of agreeing digit tests in the specified batches."""
    width = score(schedule)
    places = [b**j for j in range(width)]

    def run(i: int, table: Table) -> tuple[bool, Table]:
        start, length = 0, width + 1
        path: set[Key] = set()
        for p in schedule:
            length //= p + 1
            batch = tuple(
                (j, i // places[j])
                for j in range(start + length - 1, start + p * length, length)
            )
            equal(len(batch), p)
            path.update(batch)
            # Even with inconsistent replies the next interval is well defined.
            start += length * sum(key not in table for key in batch)
        equal(length, 1)
        return start % 2 == 0, frozenset(path)

    return run


def digits() -> None:
    """Try all targets and all cuts for several small digit catalogs."""
    checks = 0
    for schedule, b in [
        ((), 3),
        ((0, 0), 7),
        ((1,), 11),
        ((3,), 5),
        ((1, 1), 5),
        ((2, 1), 3),
        ((1, 2), 3),
        ((1, 0, 1, 1), 2),
        ((2, 2), 2),
    ]:
        run = digit_program(schedule, b)
        width = score(schedule)
        n = b**width
        for x in range(n):
            table = encode(x, b, width)
            require(len(table) <= width * b)
            for i in range(n):
                reply, path = run(i, table)
                equal(reply, i <= x)
                equal(len(path), sum(schedule))
                checks += 1
    print(f"{checks:,} comparisons over complete digit catalogs")


def separation() -> None:
    """Test near carry positions on both larger catalogs with four probes."""
    schedules = [(4,), (2, 2), (1,) * 4]
    k, b = 1920, 128
    for old, new in pairwise(schedules):
        n = b ** score(new)
        require((4 * k + 1) ** score(old) < n)
        run = digit_program(new, b)
        values = sorted(
            {
                i
                for j in range(score(new))
                for i in (b**j - 1, b**j, n - 1 - b**j, n - b**j)
            }
        )
        for x in values:
            table = encode(x, b, score(new))
            require(len(table) <= k)
            for i in values:
                result, path = run(i, table)
                equal(result, i <= x)
                equal(len(path), 4)
        print(
            f"4 probes, {new}, 2^{n.bit_length() - 1} possible positions, "
            f"{len(values) ** 2:,} sampled comparisons"
        )


def staircase(q: int, k: int) -> tuple[list[Table], list[Table]]:
    """Disjoint addresses for subproblems, one mark for the crossing."""
    rows: list[set[Key]] = [set() for _ in range(comb(q + k, q))]
    cols: list[set[Key]] = [set() for _ in rows]

    def split(a: int, b: int, lo: int, hi: int) -> None:
        if lo + 1 == hi:
            return
        mid = lo + comb(a - 1 + b, b)
        for row in rows[lo:mid]:
            row.add((lo, hi))
        for col in cols[mid:hi]:
            col.add((lo, hi))
        split(a - 1, b, lo, mid)
        split(a, b - 1, mid, hi)

    split(q, k, 0, len(rows))
    return [frozenset(r) for r in rows], [frozenset(c) for c in cols]


def stairs() -> None:
    """Count the intersecting pairs of addresses on every cell."""
    count = 0
    for q, k in product(range(6), repeat=2):
        rows, cols = staircase(q, k)
        require(all(len(row) <= q for row in rows))
        require(all(len(col) <= k for col in cols))
        for i, row in enumerate(rows):
            for j, col in enumerate(cols):
                equal(len(row & col), int(i < j))
                count += 1
    print(f"{count:,} cells checked for staircase partitions")


def ordered_list(run: Run, h: int, k: int, schedule: Schedule) -> tuple[set[int], int]:
    """Expand binary prefixes. Within each pass share the two calls per key."""
    d, q = score(schedule), sum(schedule)
    visits = 0

    def prune(rows: list[int], fixed: Table, ones: Table, n: int) -> set[int]:
        nonlocal visits
        visits += len(rows)
        groups: dict[Key, list[int]] = defaultdict(list)
        default: dict[int, bool] = {}
        for i in rows:
            default[i], path = run(i, ones)
            require(len(path) <= q)
            for a in path - fixed:
                groups[a].append(i)
        if n == 0:
            require(not groups)
        live = set(rows)
        for a, group in groups.items():
            passed = prune(group, fixed | {a}, ones, n - 1)
            passed |= prune(group, fixed | {a}, ones | {a}, n - 1)
            live.difference_update(set(group) - passed)

        # Number wrong if every prediction should be false. Move the boundary.
        left = 2 * k * (4 * k + 1) ** (n - 1) if n else 0
        wrong = sum(default[i] for i in live)
        out: set[int] = set()
        for i in rows:
            if i in live:
                wrong += -1 if default[i] else 1
                if wrong <= left:
                    out.add(i)
        require(len(out) <= (4 * k + 1) ** n)
        return out

    # At level j each entry is the start of a length 2^j block.
    front = {0}
    for j in reversed(range(h)):
        rows = [x + bit for x in sorted(front) for bit in (0, 1 << j)]
        front = prune(rows, frozenset(), frozenset(), d)
    require(visits <= 2 * h * (4 * k + 1) ** d * (2 * q + 1) ** d)
    return front, visits


def mark_list(run: Run, h: int, k: int, q: int) -> set[int]:
    """After a change of predicted bit, try each possibly missing mark."""

    def step(table: Table) -> set[int]:
        lo, hi = 0, 1 << h
        while hi - lo > 1:
            j = (lo + hi) // 2
            if run(j, table)[0]:
                lo = j
            else:
                hi = j
        choices = {lo}
        if len(table) == k:
            return choices
        watch = run(lo, table)[1]
        if hi < 1 << h:
            watch |= run(hi, table)[1]
        require(len(watch) <= 2 * q)
        for key in watch - table:
            choices |= step(table | {key})
        return choices

    out = step(frozenset())
    require(len(out) <= (2 * q + 1) ** k)
    return out


def truth(rows: tuple[int, ...], addresses: Table) -> Run:
    """Return a program looking up a different truth table on each row."""

    def run(i: int, table: Table) -> tuple[bool, Table]:
        mask = sum(1 << j for _, j in table)
        return bool(rows[i] & (1 << mask)), addresses

    return run


def enumeration() -> None:
    """All possible binary truth tables on two cells at each of three cuts."""
    keys = frozenset({(0, 0), (0, 1)})
    tests = extra = usable = feasible = 0
    for cuts in product(range(16), repeat=3):
        rows = (15, *cuts)
        program = truth(rows, keys)
        for k in range(3):
            real = set()
            for m in range(4):
                if m.bit_count() > k:
                    continue
                answers = tuple(bool(row & (1 << m)) for row in rows)
                if answers == tuple(sorted(answers, reverse=True)):
                    real.add(sum(answers) - 1)
            found, _ = ordered_list(program, 2, k, (2,))
            alternative = mark_list(program, 2, k, 2)
            require(real <= found and real <= alternative)
            extra += int(real != found & alternative)
            usable += int(bool(real))
            feasible += len(real)
            tests += 1
    equal(tests, 12288)
    require(extra > 0)
    print(
        f"{tests:,} complete families and budgets, {usable:,} feasible, "
        f"{feasible:,} total feasible positions, {extra:,} with extras on both lists"
    )


def long_input() -> None:
    """Skip almost all of a length-2^80 sequence. All simulation data is public."""
    h = 80
    center = (1 << 79) + 177
    x = center + 2
    real = frozenset({(1, center + 1), (1, center + 2)})

    def run(i: int, table: Table) -> tuple[bool, Table]:
        key = (1, i)
        return (i <= center) ^ (key in table), frozenset({key})

    for j in range(center - 4, center + 5):
        equal(run(j, real)[0], j <= x)
    first, cost = ordered_list(run, h, 2, (1,))
    second = mark_list(run, h, 2, 1)
    possible = set(range(center - 2, center + 3))
    require(possible <= first)
    equal(second, possible)
    print(
        f"2^{h} positions, {len(first)} listed in {cost:,} row visits, "
        f"{len(second)} on the other list"
    )


def main() -> None:
    """Check the construction, search costs and completeness of both lists."""
    digits()
    separation()
    stairs()
    enumeration()
    long_input()


if __name__ == "__main__":
    main()
