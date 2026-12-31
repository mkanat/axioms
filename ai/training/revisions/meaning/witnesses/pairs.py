"""Fix repeated and isolated comparisons with the same alternatives before scoring."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DATA, windows
from ai.training.revisions.meaning.witnesses.record import DIR, claims

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.meaning.witnesses.record import Claim

DRAWS = ("fixed", "unique")


class Group(NamedTuple):
    """The winning match count and all three expressions are fixed."""

    x: int
    common: int
    ranked: int
    matches: int

    def order(self) -> bytes:
        """Fix the draw order independently of any outcome."""
        code = "compare/" + "/".join(map(str, self))
        return sha256(code.encode("ascii")).digest()


def order(index: int) -> bytes:
    """Break ties by shuffled question number."""
    return sha256(f"row/{index}".encode("ascii")).digest()


def draw(
    rows: list[Claim], pages: list[int], *, unique: bool
) -> Iterator[tuple[int, int]]:
    """Draw different articles without replacement by question and then group."""
    groups: dict[Group, tuple[list[int], list[int]]] = defaultdict(lambda: ([], []))
    if len(rows) != len(pages):
        raise ValueError("Missing article address")
    for i, c in enumerate(rows):
        if c.changed and c.matches <= 2:
            g = Group(c.x, c.common, c.ranked, c.matches)
            groups[g][int(c.pages > 1)].append(i)
    terms: set[int] = set()
    used: set[int] = set()
    for g in sorted(groups, key=Group.order):
        if unique and g.x in terms:
            continue
        a, b = groups[g]
        first = sorted((i for i in a if pages[i] not in used), key=order)
        second = sorted((i for i in b if pages[i] not in used), key=order)
        pair = next(
            ((i, j) for i in first for j in second if pages[i] != pages[j]), None
        )
        if pair is not None:
            left, right = pair
            terms.add(g.x)
            used.update((pages[left], pages[right]))
            yield pair


def issue(split: str) -> None:
    """Take only the article address of each eligible exchange."""
    rows = list(claims(split))
    pages = [row.page for row in windows(DATA / split) if row.flags]
    with (DIR / f"{split}.matched").open("w", encoding="ascii") as out:
        for name in DRAWS:
            pairs = list(draw(rows, pages, unique=name == "unique"))
            for first, second in pairs:
                print(name, first, second, file=out)
            print(split, name, len(pairs), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    issue(parser.parse_args().split)
