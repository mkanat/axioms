"""Rotate whole answers between pages matched on the visible paragraph."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.ledger import Answer, Page

type Key = tuple[str, ...]
type Pairs = list[tuple[int, int]]


def properties(p: Page) -> Iterator[Key]:
    """Use no label value or generated text for assigning a control case."""
    row = p.paragraph
    final = next((s for s in reversed(row) if s.isalpha()), "")
    yield ("length", str(len(row)))
    yield ("head", *row[:2])
    yield ("tail", *row[-2:])
    yield ("last_word", final)
    yield ("edges", row[0], final)
    yield ("length_edges", str(len(row)), row[0], final)


def rotations(pages: Sequence[Page]) -> dict[str, Pairs]:
    """Move each answer to a different page once when its group permits it."""
    groups: dict[Key, list[tuple[bytes, int]]] = defaultdict(list)
    for i, p in enumerate(pages):
        if not p.paired():
            continue
        order = sha256(f"descriptions-rotate-v1|{p.ordinal}".encode()).digest()
        for key in properties(p):
            groups[key].append((order, i))
    transfers: dict[str, Pairs] = defaultdict(list)
    for key, items in groups.items():
        if len(items) < 2:
            continue
        ids = [i for _, i in sorted(items)]
        transfers[key[0]].extend(zip(ids, ids[1:] + ids[:1], strict=True))
    return transfers


def results(
    pages: Sequence[Page], answers: Sequence[Answer], pairs: Pairs
) -> dict[str, int]:
    """Count exact agreements on the same source inventory before and after rotation."""
    same_label = same_output = first = rotated = actual = other = both = 0
    for i, j in pairs:
        ref = pages[i].label
        want = answers[i].matches(ref)
        wrong = answers[j].matches(ref)
        same_label += ref == pages[j].label
        same_output += answers[i] == answers[j]
        first += answers[i].first() == ref[0]
        rotated += answers[j].first() == ref[0]
        actual += want
        other += wrong
        both += want and wrong
    return {
        "n": len(pairs),
        "same_target": same_label,
        "same_output": same_output,
        "first": first,
        "other_first": rotated,
        "exact": actual,
        "other_exact": other,
        "both_exact": both,
    }
