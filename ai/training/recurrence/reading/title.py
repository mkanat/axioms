"""Check the proposed return against titles withheld from writers and readers."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.recurrence.reading.panel import N, majority, panel, shapes
from ai.training.recurrence.reading.score import checked

if TYPE_CHECKING:
    from ai.training.recurrence.reading.panel import Item


def run(split: str) -> None:
    """Compare exact title openings with other openings of equal width and offset."""
    data, v = panel(split, every=True)
    label = shapes(data, v, split)
    repeated = checked(data, split)

    def totals(rows: list[Item]) -> list[int]:
        return [
            sum(i.t.row in repeated for i in rows),
            *(
                sum(i.proposals[k] == i.t.answer for i in rows)
                for k in ("move", "suffix")
            ),
        ]

    print("shape n majority return move suffix")
    for cat in ("title", "part", "long", "other"):
        group = [i for i in data if label[i.page] == cat]
        print(cat, len(group), sum(majority(i.t) for i in group), *totals(group))
    print(
        "origins pool titles return move suffix matched-return matched-move matched-suffix"
    )
    for joined in (False, True):
        for only_part in (False, True):
            yes: dict[tuple[int, ...], list[Item]] = defaultdict(list)
            no: dict[tuple[int, ...], list[Item]] = defaultdict(list)
            for i in data:
                b = i.t.visible[i.w : i.w + 2] if joined else ()
                key = (i.w, i.h, int(majority(i.t)), *b)
                if label[i.page] == "title":
                    yes[key].append(i)
                elif not only_part or label[i.page] == "part":
                    no[key].append(i)
            pairs = [(a, no[k]) for k, a in yes.items() if k in no]
            direct = [i for a, _ in pairs for i in a]
            expected = [Fraction() for _ in range(3)]
            for a, batch in pairs:
                for j, n in enumerate(totals(batch)):
                    expected[j] += Fraction(n * len(a), len(batch))
            print(
                "with-B" if joined else "plain",
                "part" if only_part else "all-other",
                len(direct),
                *totals(direct),
                *(round(float(x), 2) for x in expected),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=N)
    run(parser.parse_args().split)
