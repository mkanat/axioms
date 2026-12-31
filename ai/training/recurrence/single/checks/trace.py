"""Show matched whole continuations and their first supporting addresses."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.recurrence.single.checks.evidence import Materials
from ai.training.recurrence.single.checks.literal import LEADS, offsets
from ai.training.recurrence.single.checks.verify import switch

if TYPE_CHECKING:
    from ai.training.recurrence.single.checks.evidence import Turn
    from ai.training.recurrence.single.checks.literal import Words


def show(t: Turn, source: Materials, start: int, pages: dict[int, int]) -> None:
    """Display token positions for the literal choice and both donor decisions."""
    d = t.aligned
    if d is None:
        raise ValueError("No alignment")

    def text(s: Words) -> str:
        return " ".join(source.words[i] or "<End>" for i in s)

    end = source.one[(start + t.cut - 1) * 8 + 3]
    r = bisect_right(source.starts, end) - 1
    q = end - source.starts[r] + 1
    print(
        t.page.number,
        t.cut,
        t.page.page,
        "W",
        t.width,
        "L",
        d.length,
        "switch",
        switch(t, d),
    )
    print(
        "X", text(d.x), "P", text(t.page.tokens[len(d.x) : t.cut]), "|", text(t.truth)
    )
    print(
        "observed in training paragraphs",
        "P",
        d.present,
        "X",
        source.seen[d.x][1],
        "answer",
        source.seen[t.truth][1] if 0 not in t.truth else "-",
    )
    print("One", pages[r], r, q, "|", text(t.one))
    for name, site in (("Literal", d.literal), ("Move", d.site)):
        print(
            name,
            pages[site.row],
            site.row,
            site.cut,
            "Y",
            text(site.y),
            "P'",
            text(site.before),
            "|",
            text(site.plain),
        )
        label = "no return" if site.delay == 6 else f"insert X after {site.delay}"
        print(label, "|", text(site.changed))
    print("Move supporters", d.votes, "tied", d.tied)
    print()


def run(split: str, queries: set[tuple[int, int]]) -> None:
    """Identify the contributing pages using the old split assignment."""
    source = Materials(split)
    starts = offsets(split)
    selected = [t for t in source.turns() if (t.page.number, t.cut) in queries]
    if len(selected) != len(queries):
        raise ValueError("Position outside the source")
    wanted = set()
    for t in selected:
        if t.aligned:
            end = source.one[8 * (starts[t.page.number] + t.cut - 1) + 3]
            wanted.update(
                (
                    t.aligned.site.row,
                    t.aligned.literal.row,
                    bisect_right(source.starts, end) - 1,
                )
            )
    with (LEADS / "train.ids").open(encoding="ascii") as f:
        pages = {i: int(s) for i, s in enumerate(f) if i in wanted}
    for t in selected:
        show(t, source, starts[t.page.number], pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("positions", nargs="+", metavar="row/cut")
    args = parser.parse_args()
    run(
        args.split,
        {(int(r), int(q)) for r, q in (s.split("/") for s in args.positions)},
    )
