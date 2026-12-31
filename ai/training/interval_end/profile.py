"""Describe recurring intervals from B alone before examining new proposals."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator


class Opening(NamedTuple):
    """Exhibit the two signed totals and the first-arrival counts."""

    origin: str
    end: str
    n: int
    reverse: int
    first: tuple[int, ...]
    pending: tuple[int, ...]

    def mode(self) -> int:
        """Use the earliest width in case of a tie."""
        return self.first.index(max(self.first)) + 2

    def forward(self) -> int:
        """Count distinct occurrences of the origin with an arrival at +2 to +9."""
        return sum(self.first)


def intervals() -> Iterator[Opening]:
    """Read each broad positive pair, including those with a two-word origin."""
    words = Index(HERE).words
    with (WORK / "selected.tsv").open(encoding="utf-8") as f:
        for text in f:
            if not text.startswith("1\t"):
                continue
            row = list(map(int, text.split()[4:]))
            a, b, z, n = row[:4]
            yield Opening(
                " ".join(words[k] for k in (a, b) if k),
                words[z],
                n,
                sum(row[65::6]),
                tuple(row[11:58:6]),
                tuple(row[13:58:6]),
            )


def report(group: list[Opening]) -> None:
    """Give the amount of evidence shared by overlapping origins and endpoints."""
    print(
        "distinct pairs, origins, endpoints, paired origins, dominant d beyond 3",
        len(group),
        len({r.origin for r in group}),
        len({r.end for r in group}),
        sum(" " in r.origin for r in group),
        sum(r.mode() > 3 for r in group),
    )
    print(
        "origins, forward, reverse, mode",
        sum(r.n for r in group),
        sum(r.forward() for r in group),
        sum(r.reverse for r in group),
        sum(max(r.first) for r in group),
    )
    print("forward by width", *(sum(r.first[j] for r in group) for j in range(8)))


if __name__ == "__main__":
    positive = sorted(intervals(), key=Opening.forward, reverse=True)
    strong = [r for r in positive if 2 * r.forward() >= r.n]
    report(positive)
    report(strong)
    with (WORK / "profile.tsv").open("w", encoding="utf-8") as out:
        for r in strong:
            print(
                r.origin,
                r.end,
                r.n,
                r.forward(),
                r.reverse,
                *r.first,
                *r.pending,
                sep="\t",
                file=out,
            )
