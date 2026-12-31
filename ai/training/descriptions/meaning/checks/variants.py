"""Recover exact spellings of every election with equal thresholds."""

from __future__ import annotations

from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.checks.comparisons import Pair

ELECTED = Struct("<10I")
RULES = ("fraction", "anywhere", "joined", "articles", "same", "ordered", "varied")
NAMES = tuple(f"p{i}.{mode}" for i in (1, 3) for mode in RULES)
type Ballots = dict[str, list[Pair]]


def numeric(path: Path) -> Iterator[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Require valid widths, positive support and correctly padded zero positions."""
    with path.open("rb") as f:
        while raw := f.read(ELECTED.size):
            fields = ELECTED.unpack(raw)
            parts = []
            for start in (0, 3):
                block = fields[start : start + 3]
                active = tuple(k for k in block if k)
                if block[: len(active)] != active or not active:
                    raise ValueError(f"Incorrect phrase boundary in {path}")
                parts.append(active)
            if fields[6] < 3 or fields[7] < 2 or fields[8] < 2:
                raise ValueError("Unmatched minimum evidence")
            yield parts[0], parts[1]


def read(source: Path) -> Iterator[tuple[str, ...]]:
    """One pass over the vocabulary. Retain only selected spellings."""
    requested = {
        w
        for name in NAMES
        for pair in numeric(source / name)
        for phrase in pair
        for w in phrase
    }
    with (source / "words").open(encoding="utf-8") as f:
        names = {i: line.rstrip("\n") for i, line in enumerate(f) if i in requested}
    if requested != names.keys():
        raise ValueError("Missing chosen words")
    for name in NAMES:
        for x, y in numeric(source / name):
            yield name, " ".join(names[i] for i in x), " ".join(names[i] for i in y)


def keyed(values: Iterable[Pair], role: str) -> dict[tuple[str, int], Pair]:
    """Preserve the comparison condition at either end of an election."""
    result = {}
    for pair in values:
        x, y = pair if role == "X" else pair[::-1]
        key = x, y.count(" ") + 1
        if key in result:
            raise ValueError(f"Nonunique {role} selection {key}")
        result[key] = pair
    return result


def load(path: Path) -> Ballots:
    """Check both directions of each reported choice."""
    groups: Ballots = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        if next(f).strip().split() != ["rule", "source", "target"]:
            raise ValueError("Unexpected ballot fields")
        for line in f:
            name, x, y = line.rstrip("\n").split("\t")
            if name not in NAMES:
                raise ValueError(f"Unknown ballot {name}")
            groups[name].append((x, y))
    for name in NAMES:
        for role in ("X", "Y"):
            keyed(groups[name], role)
    return groups
