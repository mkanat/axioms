"""Retain anonymous independent judgments and review every split."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from .common import table
from .encode import HERE, WORK, digest


def read_votes(path: Path, n: int) -> str:
    """Check block order, count and format."""
    votes = ""
    for j, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        label, *chunks = line.split()
        marks = "".join(chunks)
        if (
            int(label) != j
            or len(marks) != min(10, n - j * 10)
            or set(marks) - set("PFU")
        ):
            raise ValueError((path, j, line))
        votes += marks
    if len(votes) != n:
        raise ValueError(path)
    return votes


def collect(stage: str, folder: Path = HERE) -> None:
    """Write a row for each display, keeping the lead's decision on splits."""
    root = WORK / stage
    notes = (root / "lead").read_text().split()
    lead = {s[:-1]: s[-1] for s in notes}
    if len(lead) != len(notes):
        raise ValueError("Repeated lead item")
    seen = set()
    rows = []
    for i in range(len(list(root.glob("p[0-9]*")))):
        items = (root / f"p{i}").read_text().splitlines()
        a, b = (read_votes(root / f"{who}{i}", len(items)) for who in "ab")
        for j, (s, x, y) in enumerate(zip(items, a, b, strict=True)):
            number, text = s.split(" ", 1)
            if number != f"{j // 10:03}.{j % 10}":
                raise ValueError(s)
            key = digest(text)[:20]
            if key in seen:
                raise ValueError("Repeated display")
            seen.add(key)
            item = f"{i:02}{j:04}"
            final = x if x == y else lead[item]
            if final not in {"P", "F", "U"}:
                raise ValueError(item)
            rows.append(f"{key}\t{item}\t{x}\t{y}\t{final}\n")
    (folder / f"{stage}-votes.tsv").write_text(
        "id\titem\ta\tb\tfinal\n" + "".join(rows)
    )


def ballots(*stages: str) -> dict[str, dict[str, str]]:
    """Identical constructions receive a single ballot pair."""
    out = {}
    for stage in stages:
        for row in table(HERE / f"{stage}-votes.tsv"):
            if row["id"] in out:
                raise ValueError(row["id"])
            out[row["id"]] = row
    return out


if __name__ == "__main__":
    collect(sys.argv[1])
