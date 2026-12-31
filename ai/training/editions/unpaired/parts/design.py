"""Vary how much material two independent collections share, keeping both sizes fixed."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.book_halves import halves
from ai.training.editions.unpaired import cohort

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.editions.lookup import Ref, Row
    from ai.training.editions.unpaired.cohort import Words

OUT = cohort.ROOT / "parts"
PAIRS = {"pilot": "bbe-ylt", "test": "one-two"}
LEVELS = {"rows": (0, 1, 2, 3, 4), "books": (0, 4)}


class Case(NamedTuple):
    """One trial with its opposite trial obtained by complementing both masks."""

    unit: str
    quarters: int
    side: str

    @property
    def name(self) -> str:
        """Keep both halves under separate paths."""
        return f"{self.unit}{self.quarters}{self.side}"

    def select(self, shard: int) -> tuple[bool, bool]:
        """Retain one element per adjacent pair on each side."""
        on_left = shard % 2 == int(self.side == "b")
        overlap = shard // 2 < self.quarters
        return on_left, on_left == overlap


CASES = tuple(
    Case(unit, quarters, side)
    for unit, levels in LEVELS.items()
    for quarters in levels
    for side in "ab"
)


def digest(salt: str, ref: Ref) -> bytes:
    """Order addresses without using the text of either edition."""
    code = f"parts-{salt} {ref.book} {ref.chapter} {ref.verse}"
    return sha256(code.encode()).digest()


def masks(refs: list[Ref]) -> dict[str, dict[Ref, int]]:
    """Balance adjacent draws within books or keep whole related books together."""
    if len(refs) < 8 or len(set(refs)) != len(refs):
        raise ValueError("Expected at least eight distinct addresses")
    # Discard up to seven addresses independently of the subsequent draw.
    keep = sorted(refs, key=lambda r: digest("keep", r))[: len(refs) // 8 * 8]
    keep.sort(key=lambda r: (r.book, digest("draw", r)))
    groups = halves(Counter(r.book for r in refs))
    return {
        "rows": {r: i % 8 for i, r in enumerate(keep)},
        "books": {r: int(groups[r.book] == "b") for r in refs},
    }


class Side(NamedTuple):
    """Map each position in a sorted inventory back to its address for auditing."""

    words: list[Words]
    refs: list[Ref]


def trials(pair: str) -> Iterator[tuple[Case, Side, Side]]:
    """Use addresses only to choose the available collections or evaluate a join."""
    rows = list(cohort.joined(pair, "train"))
    assignments = masks([row.ref for row in rows])
    a, b = pair.split("-")

    def select(case: Case, key: str, index: int) -> Side:
        mask = assignments[case.unit]
        taken: list[Row] = [
            r for r in rows if r.ref in mask and case.select(mask[r.ref])[index]
        ]
        taken.sort(key=lambda r: r.text[key])
        return Side([r.text[key] for r in taken], [r.ref for r in taken])

    for case in CASES:
        yield case, select(case, a, 0), select(case, b, 1)


def inputs(pair: str) -> None:
    """Emit two files without keys, ranks, cross-references or labels."""
    for case, left, right in trials(pair):
        base = OUT / pair / case.name
        base.mkdir(exist_ok=True, parents=True)
        for name, side in (("left", left), ("right", right)):
            with (base / f"{name}.txt").open("w", encoding="utf-8") as f:
                for words in side.words:
                    print(*words, file=f)
