"""Exhaust all positive P and Q lengths on small, isolated paragraph sets."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.gap.check.replay import LIMIT, LONGEST, Site

from .align import Result

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.gap.check.replay import Words

    from .align import Group


class Paragraph(NamedTuple):
    """Physical first address and an intact training paragraph."""

    start: int
    words: Words


def width(prompt: Words, rows: Sequence[Paragraph]) -> int:
    """Find the longest literal suffix without any index."""
    for w in range(len(prompt), 0, -1):
        if any(
            row[i : i + w] == prompt[-w:]
            for _, row in rows
            for i in range(len(row) - w + 1)
        ):
            return w
    return 0


def cost(prompt: Words, rows: Sequence[Paragraph]) -> int:
    """Count actual occurrences of every interval, including overlapping uses."""
    options = []
    for i in range(len(prompt)):
        for n in range(1, min(3, len(prompt) - i) + 1):
            target = prompt[i : i + n]
            count = sum(
                row[j : j + n] == target
                for _, row in rows
                for j in range(len(row) - n + 1)
            )
            options.append((set(range(i, i + n)), count))
    return min(a + b for (u, a), (v, b) in combinations(options, 2) if not u & v)


def retain(sites: list[Site]) -> Group:
    """Take all maximal K, then choose the largest Q for each address."""
    if not sites:
        return ()
    k = max(s.length for s in sites)
    selected = {}
    for s in sorted(sites):
        if s.length == k:
            selected[s.p] = s
    return tuple(selected.values())


def enumerate_matches(
    prompt: Words, rows: Sequence[Paragraph], minimum: int
) -> tuple[Group, ...]:
    """Compare every pair of nonempty sides directly at every source site."""
    replacement: list[Site] = []
    prompt_longer: list[Site] = []
    source_longer: list[Site] = []
    trials = (
        (start, row, end, k, left)
        for start, row in rows
        for end in range(minimum, len(row) + 1)
        for k in range(minimum, min(len(prompt), end) + 1)
        for left in range(1, k)
    )
    for start, row, end, k, left in trials:
        right = k - left
        if prompt[-right:] != row[end - right : end]:
            continue
        site = Site(start + end - 1, k + 1, right + 1)
        if len(prompt) > k:
            p = prompt[-k - 1 : -right - 1]
            if p == row[end - k : end - right]:
                prompt_longer.append(site)
            if (
                end > k
                and prompt[-right - 1] != row[end - right - 1]
                and p == row[end - k - 1 : end - right - 1]
            ):
                replacement.append(site)
        if end > k and prompt[-k:-right] == row[end - k - 1 : end - right - 1]:
            source_longer.append(site)
    shifted = prompt_longer + source_longer
    return tuple(
        map(
            retain,
            (replacement, prompt_longer, source_longer, shifted, replacement + shifted),
        )
    )


def exhaustive(prompt: Words, rows: Sequence[Paragraph]) -> tuple[int, Result]:
    """Apply the same bound, then test every placement by explicit enumeration."""
    w = width(prompt, rows)
    if w:
        for k in range(w + 1, min(len(prompt), LONGEST) + 1):
            price = cost(prompt[-k:], rows)
            if price <= LIMIT:
                return w, Result(k, price, enumerate_matches(prompt, rows, k))
    return w, Result(0, 0, ((),) * 5)
