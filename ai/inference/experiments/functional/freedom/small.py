"""Check the rank bounds and counts against all four-Entity Orderings."""

from __future__ import annotations

import math
import struct
import subprocess
import sys
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

type Order = tuple[int, ...]


def patterns() -> list[list[Order]]:
    """Group the 4,683 gap-free rank lists by the individual answers."""
    groups: dict[Order, list[Order]] = defaultdict(list)
    pairs = list(combinations(range(4), 2))
    questions = [
        (i, j) for i, j in combinations(range(6), 2) if set(pairs[i]) & set(pairs[j])
    ]
    for v in product(range(6), repeat=6):
        if set(v) != set(range(max(v) + 1)):
            continue
        groups[tuple((v[i] > v[j]) - (v[i] < v[j]) for i, j in questions)].append(v)
    if len(groups) != 3147 or sum(map(len, groups.values())) != 4683:
        raise AssertionError("Unexpected enumeration")
    return list(groups.values())


def compare(group: list[Order], line: str) -> None:
    """Compute expected constraints directly from all equivalent tables."""
    height = min(max(row) for row in group) + 1
    smallest = [v for v in group if max(v) < height]
    variable = sum(len(set(x)) > 1 for x in zip(*smallest, strict=True))
    fields = line.split(",")
    if (
        height != int(fields[3])
        or int(fields[6]) != (len(group) == 1)
        or int(fields[7]) != variable
        or abs(math.log2(len(smallest)) - float(fields[9])) > 0.00051
    ):
        raise AssertionError((line, group))


def main(executable: str) -> None:
    """Check one representative of each pattern."""
    groups = patterns()
    with TemporaryDirectory() as folder:
        params: list[Path] = []
        for i, group in enumerate(groups):
            v = group[-1]
            path = Path(folder) / str(i)
            packed = [x + 16 * y for x, y in zip(v[::2], v[1::2], strict=True)]
            path.write_bytes(struct.pack("<4sIBB3B", b"SR01", 4, 16, 4, *packed))
            params.append(path)
        lines = subprocess.check_output([executable, *params], text=True).splitlines()[
            1:
        ]
        for group, line in zip(groups, lines, strict=True):
            compare(group, line)
    print(len(groups), "answer patterns checked")


if __name__ == "__main__":
    main(sys.argv[1])
