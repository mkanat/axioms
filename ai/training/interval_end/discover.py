"""Identify endpoint pairs that recur at several positive distances in B."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.interval_end.collect import WORK

if TYPE_CHECKING:
    from pathlib import Path


def legal(n: int, positive: int, negative: int, widths: int) -> bool:
    """Require substantial, directional support spread across at least two distances."""
    return (
        positive >= 12
        and positive * 8 >= n
        and positive >= 3 * negative
        and widths >= 2
    )


def flags(row: list[int]) -> tuple[int, int, int, int]:
    """Discover by first appearance, reflection, raw counts and omitting each width."""
    n = row[3]
    a, b = row[4:58], row[58:]
    p, q = a[6::6], b[6::6]
    first, back = sum(a[7::6]), sum(b[7::6])
    spread = [int(a[k] == a[k + 1] == 3) for k in range(10, 54, 6)]
    widths = sum(spread)
    left = sum(b[k] == b[k + 1] == 3 for k in range(10, 54, 6))
    u, v = sum(p), sum(q)
    hidden = 0
    if u * 8 >= n and u >= 12 and widths >= 2:
        for i in range(8):
            if legal(n, u - p[i], v - q[i], widths - spread[i]):
                hidden |= 1 << i
    return (
        int(legal(n, first, back, widths)),
        int(legal(n, back, first, left)),
        int(legal(n, u, v, widths)),
        hidden,
    )


def discover(folder: Path = WORK) -> None:
    """Filter without referring to prompts or endpoints from the held-out books."""
    counter: Counter[str] = Counter()
    with (
        (folder / "counts.tsv").open(encoding="utf-8") as stream,
        (folder / "selected.tsv").open("w", encoding="utf-8") as out,
        (folder / "origins.tsv").open("w", encoding="utf-8") as roles,
    ):
        for line in stream:
            row = list(map(int, line.split()))
            if len(row) != 112:
                raise ValueError("Incomplete signed counts")
            keep = flags(row)
            if not any(keep):
                continue
            print(*keep, sep="\t", end="\t", file=out)
            out.write(line)
            for label, on in zip(("right", "left", "raw", "hidden"), keep, strict=True):
                if on:
                    counter[label] += 1
                    counter[label + " pairs"] += int(row[0] != 0)
            if keep[0]:
                counter["origins"] += row[3]
                counter["first"] += sum(row[11:58:6])
                print(*row[:3], file=roles)
    print(dict(counter))


if __name__ == "__main__":
    discover()
