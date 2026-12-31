"""Compare preselected writing rules at identical openings, keeping exact wins."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.editions.discover.measure import Card, Rank


def pairs() -> Iterator[tuple[str, str]]:
    """Specify the direct alternatives to each proposed step."""
    for other in (
        "literal",
        "edge_either",
        "topic_either",
        "gap",
        "gap_swap",
        "letters",
        "flip",
    ):
        yield "gap_either", other
    for other in ("literal", "edge", "topic_either", "gap_either", "edge_swap"):
        yield "edge_either", other
    for other in ("topic", "gap", "flank", "opposite", "rotate"):
        yield "edge", other
    for other in ("edge", "unused", "divide"):
        yield "again", other
    yield "third", "again"
    for name in (
        "single",
        "single_compete",
        "gap_compete",
        "ends_more_mass",
        "ends_new_mass",
        "raw_more_mass",
    ):
        yield name, "gap_either"
    yield "ends_more_mass", "raw_more_mass"
    for k in ("gap", "edge", "topic"):
        yield k + "_via", k + "_either"
        yield k + "_twice", k + "_either"
    for k in ("gap", "edge"):
        yield k + "_via", k + "_other"
        yield k + "_same_n", k + "_direct"
        yield k + "_novel", k + "_either"


def change(
    sample: Sequence[int],
    before: Sequence[Rank],
    after: Sequence[Rank],
    refs: Sequence[Card],
) -> tuple[str, ...]:
    """Count newly unique hits and unique losses before giving credit for ties."""
    wins = losses = 0
    books: Counter[str] = Counter()
    delta = 0.0
    for i in sample:
        old, new = before[i].top(), after[i].top()
        wins += new == 1 and old < 1
        losses += old == 1 and new < 1
        books[refs[i].book] += int(new == 1) - int(old == 1)
        delta += new - old
    return (
        str(wins),
        str(losses),
        f"{delta:.4f}",
        str(sum(k > 0 for k in books.values())),
        str(sum(k < 0 for k in books.values())),
    )


def save(
    path: Path,
    ledger: dict[str, list[Rank]],
    groups: Iterator[tuple[str, list[int]]],
    refs: list[Card],
) -> None:
    """Preserve a paired audit for the main questions and screens."""
    with path.open("w", encoding="ascii") as f:
        print(
            "group method against gains losses net books_up books_down".replace(
                " ", "\t"
            ),
            file=f,
        )
        for group, sample in groups:
            if group not in {"all", "clear", "broad", "broad_clear"}:
                continue
            for method, prior in pairs():
                if method in ledger and prior in ledger:
                    print(
                        group,
                        method,
                        prior,
                        *change(sample, ledger[prior], ledger[method], refs),
                        sep="\t",
                        file=f,
                    )
