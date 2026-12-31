"""Read first-position preferences with actual and equal directional counts."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator


class Preferences(NamedTuple):
    """Strict support for the issued answer, a tie or strict support for its rival."""

    issued: int
    tied: int
    rival: int


class Decision(NamedTuple):
    """Preferences when the author agrees first with each possible candidate."""

    a: Preferences
    b: Preferences
    neither: int

    def issued_credit(self) -> int:
        """Use twice the credit when the issued answer is correct."""
        return 2 * self.a.issued + self.a.tied

    def rival_credit(self) -> int:
        """Reverse the comparison when the rival is correct."""
        return 2 * self.b.rival + self.b.tied

    def fields(self) -> tuple[str, ...]:
        """Show actual and balanced scores using the same trials and tie policy."""
        a, b = sum(self.a), sum(self.b)
        x, y = self.issued_credit(), self.rival_credit()
        return (
            str(a + b + self.neither),
            str(a),
            str(b),
            str(self.neither),
            ratio(a, a + b),
            ratio(x, 2 * a),
            ratio(y, 2 * b),
            ratio(x + y, 2 * (a + b)),
            ratio(x * b + y * a, 4 * a * b),
            str(self.b.rival),
            str(self.a.rival),
        )


def ratio(n: int, d: int) -> str:
    """Format a fraction as a percentage, explicitly retaining missing values."""
    return f"{100 * n / d:.4f}" if d else "-"


def groups(path: Path, metric: str) -> Iterator[tuple[str, str, Decision]]:
    """Read both reports using the same conditional preference orientation."""
    rows = [
        line.split() for line in path.read_text(encoding="utf-8").splitlines() if line
    ]
    start = next(
        i
        for i, row in enumerate(rows)
        if row[:4] == ["writer", "panel", "correct", "n"]
    )
    index = rows[start].index(metric)
    data: dict[tuple[str, str], dict[str, Preferences]] = defaultdict(dict)
    for fields in rows[start + 1 :]:
        key = fields[0], fields[1]
        labels = data[key]
        values = tuple(map(int, fields[index].split("/")))
        if len(values) != 3 or sum(values) != int(fields[3]) or fields[2] in labels:
            raise ValueError("Expected three preference counts for each condition")
        labels[fields[2]] = Preferences(*values)
    for (writer, panel), records in data.items():
        a, b, c = (
            records.get(k, Preferences(0, 0, 0)) for k in ("issued", "rival", "neither")
        )
        totals = tuple(sum(values) for values in zip(a, b, c, strict=True))
        if totals != records["all"]:
            raise ValueError("Missing direction")
        yield writer, panel, Decision(a, b, sum(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("metrics", nargs="+")
    parser.add_argument("--writer")
    parser.add_argument("--panel")
    args = parser.parse_args()
    print(
        "writer panel metric n issued rival neither always_issued A B ordinary equal gain lost"
    )
    for name in args.metrics:
        for method, group, result in groups(args.report, name):
            if args.writer and args.writer != method:
                continue
            if args.panel and args.panel != group:
                continue
            print(method, group, name, *result.fields())
