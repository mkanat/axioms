"""Separate assignment sampling from the word-position comparisons."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from typing import TYPE_CHECKING, Literal

from ai.training.corpus.prepare import number
from ai.training.meaning.run import summary

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.scale_meaning.transfer import Hole

type Design = Literal["priority", "once", "legacy", "all"]


def old_key(hole: Hole, answer: str, *, ids: bool) -> int:
    """Reconstruct the former sampling key, optionally removing article IDs."""
    prefix = f"{hole.doc}/" if ids else ""
    return number(f"{prefix}{hole.frame}/{answer}")


def proposals(
    holes: list[Hole],
    targets: Sequence[tuple[str, ...]],
    *,
    design: Design,
    seed: int,
) -> Iterator[tuple[int, int]]:
    """Order index pairs before checking either possible assignment."""
    if design == "legacy":
        # Reproduce the original, biased procedure only for the audit.
        order = sorted(
            range(len(holes)),
            key=lambda i: old_key(holes[i], holes[i].answer, ids=True),
        )
        for i in reversed(range(len(order))):
            for j in range(i):
                yield order[i], order[j]
        return

    groups: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for index, target in enumerate(targets):
        groups[target].append(index)
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    for indices in groups.values():
        if design == "all":
            yield from combinations(indices, 2)
        elif design == "once":
            rng.shuffle(indices)
            for k in range(1, len(indices), 2):
                yield indices[k - 1], indices[k]
        else:
            # Every unordered pair gets a random priority and an independent
            # presentation order, including pairs that will be rejected.
            pairs = list(combinations(indices, 2))
            rng.shuffle(pairs)
            for i, j in pairs:
                yield (i, j) if rng.getrandbits(1) else (j, i)


def checks(pairs: list[tuple[Hole, Hole]]) -> None:
    """Try to guess the assignment from the old key, with and without IDs."""
    for ids in (True, False):
        signed: Counter[int] = Counter()
        magnitude: Counter[int] = Counter()
        for a, b in pairs:
            actual = old_key(a, a.answer, ids=ids) - old_key(b, b.answer, ids=ids)
            swapped = old_key(a, b.answer, ids=ids) - old_key(b, a.answer, ids=ids)
            signed[(actual > swapped) - (actual < swapped)] += 1
            magnitude[(abs(actual) > abs(swapped)) - (abs(actual) < abs(swapped))] += 1
        print(
            "With IDs" if ids else "No IDs",
            "signed",
            summary(signed),
            "absolute",
            summary(magnitude),
        )
