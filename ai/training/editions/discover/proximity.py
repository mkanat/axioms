"""Post-study test of the simpler rule of choosing the closer relative position."""

from __future__ import annotations

import csv
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.editions.discover.common import HERE, PRIMARY
from ai.training.editions.discover.measure import cards

if TYPE_CHECKING:
    from ai.training.editions.discover.measure import Card


def farther(record: dict[str, str], lengths: dict[int, Card]) -> bool:
    """Compare token midpoints, scaled by the product of the row lengths."""
    prompt = lengths[int(record["row"])]
    centre = (2 * int(record["i"]) + 1) * prompt.right_size
    a, b = (
        abs(centre - (2 * int(record[key]) + 1) * prompt.left_size)
        for key in ("j", "k")
    )
    if a == b:
        raise ValueError("No unique closer position")
    return a > b


def include(row: dict[str, str], group: str) -> bool:
    """Recover the original competing subset using the training fractions."""
    if group != "weaker":
        return group == row["panel"]
    return row["panel"] == "competing" and Fraction(row["support_y"]) <= Fraction(
        row["support_z"]
    )


def check() -> None:
    """Do not ask for new ratings. Count who qualifies on the same displays."""
    lengths = {s.row: s for s in cards(PRIMARY, "test", "full")}
    with (HERE / "tables" / "panel.tsv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    print(
        "group rating cases agree aligned closer aligned_only closer_only".replace(
            " ", "\t"
        )
    )
    for group in ("competing", "weaker", "recovered"):
        chosen = [r for r in rows if include(r, group)]
        other = [farther(r, lengths) for r in chosen]
        for rating in ("M", "MP"):
            hit = [set(r["votes_y"]) <= set(rating) for r in chosen]
            near = [
                set(r["votes_z" if z else "votes_y"]) <= set(rating)
                for r, z in zip(chosen, other, strict=True)
            ]
            pairs = list(zip(hit, near, strict=True))
            print(
                group,
                rating,
                len(chosen),
                other.count(False),
                sum(hit),
                sum(near),
                pairs.count((True, False)),
                pairs.count((False, True)),
                sep="\t",
            )


if __name__ == "__main__":
    check()
