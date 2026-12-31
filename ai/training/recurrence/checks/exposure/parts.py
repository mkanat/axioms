"""Request every contiguous part of each six-token answer's alphabetic words."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.recurrence.checks.exposure.prepare import OUT
from ai.training.recurrence.checks.exposure.project import letters, requests

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.checks.exposure.project import Words


def spans(words: Words) -> Iterator[tuple[int, int]]:
    """Index all nonempty consecutive Collections in order of increasing width."""
    for n in range(1, len(words) + 1):
        for i in range(len(words) - n + 1):
            yield i, i + n


def sequences() -> list[Words]:
    """Combine the two splits, including all unshortened alphabetic replies."""
    parts: set[Words] = set()
    for query in requests():
        words = letters(query)
        parts.update(words[i:j] for i, j in spans(words))
    return sorted(parts)


def run() -> None:
    """Save a query set without looking at any outcomes."""
    parts = sequences()
    with (OUT / "pieces").open("w", encoding="utf-8") as dest:
        for seq in parts:
            print(len(seq), *seq, file=dest)
    print(len(parts), "different consecutive parts")


if __name__ == "__main__":
    run()
