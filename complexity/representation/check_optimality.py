"""Compare a finite report table with the optimum over reversible encodings.

Use one character per encoded pattern in alphabetical order (AA, AB, BA, BB
for two positions). Equal characters denote equal reports. Run with no
argument to check examples from The Cost of Representation.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from itertools import product


def dimensions(table: str) -> int:
    """Count the signs needed to index this full report table."""
    size = len(table)
    if size <= 1 or size & (size - 1):
        raise ValueError("Provide a power of two reports, at least two.")
    return size.bit_length() - 1


def optimum(table: str) -> int:
    """Section 5.1. The lowest set bit is the largest dividing power of two."""
    n = dimensions(table)
    block = min(m & -m for m in Counter(table).values())
    return n - (block.bit_length() - 1)


def _minimum(rows: tuple[tuple[str, int], ...]) -> int:
    """Optimize a tree with a prescribed action cost for each terminal label."""

    @cache
    def cost(part: tuple[tuple[str, int], ...]) -> int:
        if part.count(part[0]) == len(part):
            return part[0][1]
        n = len(part).bit_length() - 1
        result = n + max(price for _, price in part)
        for bit in range(n):
            mask = 1 << bit
            left = tuple(r for i, r in enumerate(part) if not (i & mask))
            right = tuple(r for i, r in enumerate(part) if i & mask)
            if left != right:
                result = min(result, 1 + max(cost(left), cost(right)))
        return result

    return cost(rows)


def minimum_reads(table: str) -> int:
    """Section 8.3. Each recursive call removes one more position."""
    dimensions(table)
    return _minimum(tuple((report, 0) for report in table))


def preparation(table: str, encoding: list[int]) -> int:
    """Section 8.4. Charge one decision for each required change of sign."""
    n = dimensions(table)
    if sorted(encoding) != list(range(len(table))):
        raise ValueError("The encoding must list every pattern index exactly once.")
    rows = []
    for source, dest in enumerate(encoding):
        changes = source ^ dest
        instruction = "".join(
            "AB"[(dest >> i) & 1] if changes & (1 << i) else "-" for i in range(n)
        )
        rows.append((instruction, changes.bit_count()))
    return _minimum(tuple(rows))


def common_signs(table: str, report: str) -> str:
    """Show positions fixed across one report class, with '-' for the others."""
    n = dimensions(table)
    indices = [i for i, r in enumerate(table) if r == report]
    if not indices:
        raise ValueError("This report never occurs.")
    varying = 0
    for i in indices:
        varying |= i ^ indices[0]
    return "".join(
        "-" if varying & (1 << b) else "AB"[(indices[0] >> b) & 1]
        for b in reversed(range(n))
    )


def _expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError((actual, expected))


def examples() -> None:
    """Check the structural criterion against the recursion and test §9."""
    for reports in product("01", repeat=8):
        table = "".join(reports)
        best = optimum(table)
        actual = minimum_reads(table)
        if not best <= actual <= dimensions(table):
            raise AssertionError((table, best, actual))
        if table.count("1") in {1, 2, 4}:
            fixed = 3 - common_signs(table, "1").count("-")
            _expect(actual == best, fixed == best)

    _expect(minimum_reads("1001000000001001"), 4)
    _expect(optimum("1001000000001001"), 2)
    _expect((minimum_reads("abcd"), optimum("abcd")), (2, 2))
    _expect(preparation("1010", [1, 0, 2, 3]), 3)
    _expect(preparation("1010", [0, 1, 2, 3]), 0)

    rows: list[tuple[str, ...]] = list(product("AB", repeat=6))
    converted = {}
    costs = []
    encoding = []

    def encode(row: tuple[str, ...]) -> tuple[str, ...]:
        return (*row[:2], "A" if row.count("A") % 2 else "B")

    for row in rows:
        a, b = row[:3], row[3:]
        code = encode(a) + encode(b)
        _expect(encode(code[:3]) + encode(code[3:]), row)
        report = int(a.count("A") % 2 == b.count("A") % 2 == 1)
        _expect(report, int(code[2] == code[5] == "A"))
        converted[code] = str(report)
        encoding.append(rows.index(code))
        writes = sum(x != y for x, y in zip(row, code, strict=True))
        costs.append(6 + writes + 5 * 2)
    _expect(max(costs), 18)
    table = "".join(converted[row] for row in rows)
    _expect(common_signs(table, "1"), "--A--A")
    _expect((minimum_reads(table), optimum(table)), (2, 2))
    _expect(preparation(table, encoding), 8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", nargs="?")
    parser.add_argument(
        "--encoding",
        type=int,
        nargs="+",
        help="Zero-based encoded index of each original pattern, in order.",
    )
    args = parser.parse_args()
    if args.table is None:
        if args.encoding is not None:
            parser.error("Supply a report table with --encoding.")
        examples()
        print("All examples passed.")
    else:
        try:
            best = optimum(args.table)
            if args.encoding is not None:
                work = preparation(args.table, args.encoding)
                print(
                    f"Preparing this representation takes {work} actions in the worst case."
                )
        except ValueError as error:
            parser.error(str(error))
        actual = minimum_reads(args.table)
        print(f"Minimum reads in this representation = {actual}")
        print(f"Minimum reads over reversible representations = {best}")
        print("Optimal for reading." if actual == best else "Fewer reads are possible.")
