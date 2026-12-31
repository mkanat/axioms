"""Summarize the complete sweep and check the original results query by query."""

from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from itertools import islice
from math import comb
from typing import TYPE_CHECKING

from .prepare import TASKS, WORK
from .report import COLUMNS, report, save, sha

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Counts = dict[tuple[str, int, int], Counter[str]]
type Observations = list[int]
type Matched = list[Observations]
OUTPUT = (
    "n",
    "answers",
    "empty",
    "sole_correct",
    "sole_wrong",
    "multiple",
    "retains",
    "extra_over_joint",
    "narrows",
    "loses_actual",
    "first_sufficient",
    "min_one_subset",
    "unique_subset",
    "needs_more_together",
)
CENSUS = (
    "task",
    "scale",
    "min_pages",
    "interior",
    "depth",
    "groups",
    "uses",
    "joint_sides",
    "joint_pooled",
    "sides_pooled",
    "varied",
    "varied_uses",
    "varied_joint_sides",
    "varied_joint_pooled",
    "varied_sides_pooled",
)


def census() -> None:
    """Check sizes and repeat the full table with edge cases excluded."""
    lines: list[str] = ["\t".join(CENSUS)]
    for task, s in [("mass", 0), ("mobility", 0), ("meaning", 0), ("meaning", 2)]:
        prefix = WORK / task
        actual = prefix.with_suffix(f".factorsize{s}").read_bytes()
        if actual != (WORK / f"{task}{s}.counts").read_bytes():
            raise ValueError("Different reference articles")
        group = (
            prefix.with_suffix(f".factor{s}").read_text(encoding="ascii").splitlines()
        )
        if len(group) != 8:
            raise ValueError("Incomplete census")
        for i, row in enumerate(group):
            fields = row.split()
            if fields[:5] != [task, str(s), "20", str(i // 4), str(1 + i % 4)]:
                raise ValueError("Bad census order")
            g, n, a, b, c, v, m, x, y, z = map(int, fields[5:])
            if (
                not 0 <= b <= min(a, c) <= max(a, c) <= g <= n
                or not 0 <= y <= min(x, z) <= max(x, z) <= v <= g
                or m > n
            ):
                raise ValueError("Counts violate projection constraints")
            if not i % 4 and (b != a or y != x or c != g or z != v):
                raise ValueError("One column differs from one side")
        lines.extend(group)
    save("factor.tsv", "\n".join(lines) + "\n")


def records(task: str) -> Iterator[tuple[Observations, Matched]]:
    """Read one order record and five views per scale, without reordering."""
    names = [WORK / f"{task}{s}" for s in range(3)]
    with ExitStack() as stack:
        queries = stack.enter_context((WORK / f"{task}.query").open(encoding="ascii"))
        raw = stack.enter_context((WORK / f"{task}.result").open(encoding="ascii"))
        views = [
            stack.enter_context(p.with_suffix(".views").open(encoding="ascii"))
            for p in names
        ]
        data = [
            stack.enter_context(p.with_suffix(".subsets").open(encoding="ascii"))
            for p in names
        ]
        full = stack.enter_context((WORK / f"{task}.full").open("w", encoding="ascii"))
        for request, *answers in zip(queries, *data, strict=True):
            q = list(map(int, request.split()))
            rows = [list(map(int, line.split())) for line in answers]
            for s, src in enumerate(views):
                frame = list(islice(src, 5))
                if (s < 2 or task == "meaning") and frame != list(islice(raw, 5)):
                    raise ValueError("Different projection results")
                full.writelines(frame)
                check(q[0], rows[s], [list(map(int, x.split())) for x in frame])
                if s and any(
                    a < b for a, b in zip(rows[s][1:19], rows[s - 1][1:19], strict=True)
                ):
                    raise ValueError("A larger sample removed evidence")
            yield q, rows
        if raw.readline() or any(f.readline() for f in views):
            raise ValueError("Unexpected remaining rows")


def check(page: int, row: Observations, views: Matched) -> None:
    """Test the logical implications of requiring every subset of a given size."""
    if (
        row[0] != page
        or len(row) != 21
        or len(views) != 5
        or any(v[0] != page for v in views)
    ):
        raise ValueError("Missing or mismatched observations")
    if (
        row[1:3] != views[0][3:5]
        or row[3:5] != views[4][3:5]
        or row[17:19] != views[4][7:9]
    ):
        raise ValueError("Subset endpoints changed")
    for t in range(1, 9):
        i = 2 * t + 1
        a, b = row[i : i + 2]
        if not 0 <= b <= min(a, 1) or a > row[i - 2] or b > row[i - 1]:
            raise ValueError("Additional constraints grew the set")
        if t <= 4 and (a > views[t][5] or b > views[t][6]):
            raise ValueError("Subset result outside the sides")
        if t % 2 == 0 and (a > views[t // 2][7] or b > views[t // 2][8]):
            raise ValueError("Subset result outside central joint")
    k, n = row[19:]
    if row[17:19] == [1, 1]:
        if k > 8 or not 1 <= n <= comb(8, k) or row[1 + 2 * k] != 1:
            raise ValueError("Invalid distinguishing subset")
    elif k != 9 or n != 0:
        raise ValueError("No unique answer to explain")


def tally(counts: Counts, row: Observations, s: int, panel: str) -> None:
    """Record the order and the size of a smallest single distinguishing subset."""
    m, ways = row[19:]
    first = min((i for i in range(9) if row[1 + 2 * i] == 1), default=9) if ways else 9
    if (row[1] == 2 and first != m) or first > m:
        raise ValueError("Wrong minimum on binary choices")
    for t in range(9):
        c = counts[(panel, s, t)]
        n, ok = row[1 + 2 * t : 3 + 2 * t]
        c["n"] += 1
        c["answers"] += n
        c["empty"] += n == 0
        c["sole_correct"] += n == ok == 1
        c["sole_wrong"] += n == 1 and not ok
        c["multiple"] += n > 1
        c["retains"] += ok
        c["extra_over_joint"] += n - row[17]
        c["narrows"] += n > row[17]
        c["loses_actual"] += ok > row[18]
        c["first_sufficient"] += t == first
        c["min_one_subset"] += t == m
        c["unique_subset"] += t == m and ways == 1
        c["needs_more_together"] += t == first and t < m


def summarize(task: str) -> list[str]:
    """Also report interior queries and a single vote per distinct visible input."""
    counts: Counts = defaultdict(Counter)
    seen: set[tuple[int, ...]] = set()
    for request, rows in records(task):
        key = tuple(request[3:-1])
        for s, row in enumerate(rows):
            tally(counts, row, s, "all")
            if rows[0][1] > 1:
                tally(counts, row, s, "fixed")
            if row[1] > 1:
                tally(counts, row, s, "ambiguous")
                if all(key[2:]):
                    tally(counts, row, s, "interior")
                if key not in seen:
                    tally(counts, row, s, "distinct")
        seen.add(key)
    return [
        "\t".join([task, p, str(s), str(t), *(str(c[v]) for v in OUTPUT)])
        for (p, s, t), c in sorted(counts.items())
    ]


def size(task: str) -> list[str]:
    """Combine the nested reference counts and compare original sizes."""
    lines: list[str] = []
    for s in range(3):
        data = (WORK / f"{task}{s}.counts").read_text(encoding="ascii").splitlines()
        if len(data) != s + 1 or data[:-1] != lines:
            raise ValueError("Different sample sizes")
        lines = data
    old = (WORK / f"{task}.size").read_text(encoding="ascii").splitlines()
    if old != lines[: len(old)]:
        raise ValueError("Original reference sizes changed")
    return [task + "\t" + x for x in lines]


def main() -> None:
    """Report full-corpus increases separately from the planned comparisons."""
    census()
    orders: list[str] = ["\t".join(["task", "sample", "scale", "order", *OUTPUT])]
    extra: list[str] = [
        "\t".join(("task", "sample", "scale", "depth", "view", *COLUMNS))
    ]
    tables: list[Path] = []
    sizes = ["task\tscale\tpages\trows\ttokens\tobservations"]
    for task in TASKS:
        print(task, flush=True)
        orders.extend(summarize(task))
        lines = report(WORK / f"{task}.full", 3)
        if task != "meaning":
            extra.extend(task + "\t" + line for line in lines if line.split()[1] == "2")
        sizes.extend(size(task))
        for s in range(3):
            tables.extend(
                WORK / f"{task}{s}.{suffix}" for suffix in ("views", "subsets")
            )
    save("orders.tsv", "\n".join(orders) + "\n")
    save("additional.tsv", "\n".join(extra) + "\n")
    save("scales.tsv", "\n".join(sizes) + "\n")
    save("sweep.sha256", "".join(map(sha, tables)))


if __name__ == "__main__":
    main()
