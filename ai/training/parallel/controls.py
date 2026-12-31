"""Check for shorter explanations of the prompt completion results."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.parallel.align import winners

if TYPE_CHECKING:
    from ai.training.parallel.align import Row


def contiguous(history: list[Row], prefix: Row) -> tuple[int, list[Row]]:
    """Copy after the longest gapless match ending at the visible boundary."""
    for width in range(len(prefix), 0, -1):
        suffix = prefix[-width:]
        endings = [
            row[i:]
            for row in history
            for i in range(width, len(row) + 1)
            if row[i - width : i] == suffix
        ]
        if endings:
            return width, winners(endings)
    return 0, []


def words(row: Row) -> Row:
    """Ignore capitalization, punctuation and non-alphabetic tokens."""
    return tuple(mass.casefold() for mass in row if mass.isalpha())


def fresh(history: list[Row], prefix: Row, answer: Row) -> bool:
    """Check for a new contiguous sequence of alphabetic words."""
    pattern = words(answer)
    return bool(pattern) and not any(
        row[i : i + len(pattern)] == pattern
        for row in map(words, [*history, prefix])
        for i in range(len(row) - len(pattern) + 1)
    )


def edit(history: list[Row], prefix: Row, *, repeat: bool = False) -> list[Row]:
    """Apply a shared change after each word pair's longest common prefix."""
    width = len(prefix)
    if len(history) < 2 or any(len(row) != width + 1 for row in history):
        return []
    different = [i for i, x in enumerate(prefix) if any(r[i] != x for r in history)]
    if len(different) != 1:
        return []
    (pos,) = different
    query = prefix[pos]
    pairs = [(r[pos], r[-1]) for r in history]
    changes: set[tuple[str, str]] = set()
    for a, b in pairs:
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]:
            i += 1
        changes.add((a[i:], b[i:]))
    if len(changes) == 1:
        old, new = changes.pop()
        if query.endswith(old):
            return [(query[: len(query) - len(old)] + new,)]
    if repeat and all(b.startswith(a + a[-1]) for a, b in pairs):
        endings = {b[len(a) + 1 :] for a, b in pairs}
        if len(endings) == 1:
            return [(query + query[-1] + endings.pop(),)]
    return []
