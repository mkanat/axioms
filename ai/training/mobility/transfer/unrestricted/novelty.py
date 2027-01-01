"""Measure exact-distance novelty in the fixed unrestricted inventories."""

from __future__ import annotations

from collections import Counter
from csv import DictReader
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.compose.books.generate import (
    eligible,
    evidence,
    fingerprint,
    mapping,
    titles,
)
from ai.training.mobility.transfer.unrestricted.generate import (
    HERE,
    Draw,
    Inventory,
    lookup,
    tokens,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

GROUPS = ("unrestricted", "distinct", "adjacent")
PANELS = {"paragraph", "candidate", "book"}
type Replacement = tuple[int, int]


def new_pairs(
    witnessed: list[list[int]],
    first: Replacement,
    second: Replacement,
    third: Replacement,
) -> int:
    """Count unwitnessed replacements in their resulting order and distance."""
    i, a = first
    j, b = second
    k, c = third
    return sum(
        (
            witnessed[a][b] & (1 << (j - i)) == 0,
            witnessed[a][c] & (1 << (k - i)) == 0,
            witnessed[b][c] & (1 << (k - j)) == 0,
        )
    )


def paragraphs(
    substitutes: dict[str, int], training: set[bytes]
) -> Iterator[tuple[str, list[Replacement]]]:
    """Read complete, unique, training-absent paragraphs with three mapped positions."""
    copies = Counter[bytes]()
    mapped: dict[bytes, tuple[str, list[Replacement]]] = {}
    for doc in titles():
        for _, words in tokens(doc):
            if not eligible(words):
                continue
            key = fingerprint(words)
            copies[key] += 1
            if copies[key] != 1 or key in training:
                continue
            changes = [
                (i, substitutes[w]) for i, w in enumerate(words) if w in substitutes
            ]
            if len(changes) >= 3:
                mapped[key] = (doc, changes)
    for key, item in mapped.items():
        if copies[key] == 1:
            yield item


def census(
    substitutes: dict[str, int], witnessed: list[list[int]], training: set[bytes]
) -> None:
    """Count paragraphs, titles and candidates at each number of novel pairs."""
    counts = Inventory()
    for doc, changes in paragraphs(substitutes, training):
        ways = {group: [0] * 4 for group in GROUPS}
        for first, second, third in combinations(changes, 3):
            new = new_pairs(witnessed, first, second, third)
            ways["unrestricted"][new] += 1
            # The map is one-to-one, so distinct replacements imply distinct sources.
            if len({first[1], second[1], third[1]}) != 3:
                continue
            ways["distinct"][new] += 1
            if second[0] - first[0] == 1 or third[0] - second[0] == 1:
                ways["adjacent"][new] += 1
        for group, bins in ways.items():
            for new, count in enumerate(bins):
                counts.record(doc, f"{group}/{new}", count)
    if counts.rows["adjacent/3"] != 3_166 or len(counts.books["adjacent/3"]) != 1_063:
        raise ValueError(
            "Novel distinct adjacent coverage differs from the book experiment"
        )
    with (HERE / "novelty.tsv").open("w", encoding="utf-8") as out:
        print("group\tnew\tbooks\tparagraphs\tchoices", file=out)
        for group in GROUPS:
            for new in range(4):
                key = f"{group}/{new}"
                print(
                    group,
                    new,
                    len(counts.books[key]),
                    counts.rows[key],
                    counts.choices[key],
                    sep="\t",
                    file=out,
                )


def samples(substitutes: dict[str, int], witnessed: list[list[int]]) -> None:
    """Annotate the three short triple panels in their saved draw order."""
    with (HERE / "draws.tsv").open(encoding="utf-8") as source:
        draws = [
            Draw(
                row["panel"],
                int(row["draw"]),
                row["doc"],
                int(row["row"]),
                tuple(map(int, row["edits"].split(","))),
            )
            for row in DictReader(source, delimiter="\t")
            if row["panel"] in PANELS
        ]
    texts = lookup(draws)
    with (HERE / "sample-novelty.tsv").open("w", encoding="utf-8") as out:
        print("panel\tdraw\tnew\twords", file=out)
        for draw in draws:
            words = texts[(draw.doc, draw.number)]
            first, second, third = ((i, substitutes[words[i]]) for i in draw.edits)
            new = new_pairs(witnessed, first, second, third)
            print(
                draw.panel,
                draw.draw,
                new,
                len({words[i] for i in draw.edits}),
                sep="\t",
                file=out,
            )


def main() -> None:
    """Build both diagnostics from the same training evidence."""
    fixed = mapping()
    ids = {word: i for i, word in enumerate(fixed)}
    witnessed, training = evidence(ids)
    substitutes = {word: ids[replacement] for word, replacement in fixed.items()}
    census(substitutes, witnessed, training)
    samples(substitutes, witnessed)


if __name__ == "__main__":
    main()
