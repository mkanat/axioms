"""Locate development examples of two missed predictions and a second author's wording."""

from __future__ import annotations

from bisect import bisect_right
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.joint.check.collect import words
from ai.training.prose.joint.run import WORK

if TYPE_CHECKING:
    from collections.abc import Sequence

FIELDS = Struct("<21I")


def readings(path: str, first: Sequence[int]) -> dict[str, tuple[int, int]]:
    """Use the first short, clear pair of each kind where both answers missed locally."""
    chosen: dict[str, tuple[int, int]] = {}
    with (WORK / "alternatives" / "dev" / path).open("rb") as source:
        while line := source.read(FIELDS.size):
            rec = FIELDS.unpack(line)
            i, _, flags = rec[:3]
            if flags & 24 or not flags & 32:
                continue
            cut = i - first[bisect_right(first, i) - 1] + 1
            if cut < 5 or (path.startswith("whole") and cut > 14):
                continue
            if bool(rec[-1]) == bool(rec[-2]):
                continue
            article = rec[-1] or rec[-2]
            key = ("joint" if rec[-1] else "literal") + (
                "_new" if flags & 2 else "_known"
            )
            if flags & 4:
                key += "_words"
            chosen.setdefault(key, (i, article - 1))
    return chosen


def trace(
    data: Paragraphs, first: Sequence[int], i: int, view: str
) -> tuple[str, str, str]:
    """Recover a source fragment and stable revision address."""
    r = bisect_right(first, i) - 1
    cut = i - first[r] + 1
    tokens = data.text(r).casefold().split()
    width = cut if view.startswith("whole") else 5
    answer = 1 if view.endswith("1") else 6
    page = data.by_row(r)
    return (
        " ".join(tokens[cut - width : cut]),
        " ".join(tokens[cut : cut + answer]) or "<End>",
        f"{page.title} {page.revision_url}",
    )


def main() -> None:
    """Limit the retrievable material to the two contexts and their endings."""
    first = [s - r - 2 for r, s in enumerate(words(WORK.parent / "dev" / "starts"))]
    with Paragraphs("dev") as data:
        for view in ("whole.1", "whole.6", "five.1", "five.6"):
            for role, (i, j) in sorted(readings(view, first).items()):
                opening, local, one = trace(data, first, i, view)
                other, written, two = trace(data, first, j, view)
                if opening != other or local == written or one == two:
                    raise ValueError(
                        "Source context, difference or article identity changed"
                    )
                print(view, role, i, j, opening, local, written, one, two, sep="\t")


if __name__ == "__main__":
    main()
