"""Read the two additional editions with the original address and row types."""

from __future__ import annotations

from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.corpus.editions import lookup

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

DEST = lookup.DEST / "unpaired" / "fresh"
EDITIONS = ("one", "two")


def addresses(split: str, root: Path = DEST) -> Iterator[lookup.Ref]:
    """Require positive, unique, ordered addresses from the original book split."""
    if split not in lookup.SPLITS:
        raise ValueError(f"Unknown split {split}")
    previous = (-1, 0, 0)
    with (root / f"{split}.ids").open(encoding="utf-8") as source:
        for line in source:
            book, chapter, verse = line.split()
            ref = lookup.Ref(book, int(chapter), int(verse))
            if (
                lookup.partition(book) != split
                or min(ref.chapter, ref.verse) < 1
                or ref.key() <= previous
            ):
                raise ValueError(f"Invalid or unordered address {ref}")
            previous = ref.key()
            yield ref


def rows(
    split: str, editions: Sequence[str] = EDITIONS, root: Path = DEST
) -> Iterator[lookup.Row]:
    """Yield zero-based rows with the original case and punctuation."""
    if (
        split not in lookup.SPLITS
        or not editions
        or len(set(editions)) != len(editions)
    ):
        raise ValueError("Expected one split and distinct editions")
    if any(e not in EDITIONS for e in editions):
        raise ValueError("Unknown edition")
    with ExitStack() as files:
        data = [
            files.enter_context((root / f"{split}.{e}.txt").open(encoding="utf-8"))
            for e in editions
        ]
        for i, (ref, lines) in enumerate(
            zip(addresses(split, root), zip(*data, strict=True), strict=True)
        ):
            text = {
                e: tuple(line.split()) for e, line in zip(editions, lines, strict=True)
            }
            if not all(text.values()):
                raise ValueError(f"Empty text at row {i}")
            yield lookup.Row(i, ref, text)
