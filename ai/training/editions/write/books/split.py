"""Partition the training addresses without reading target test passages."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.editions.write.run import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

HERE = Path(__file__).parent
DATA = OUT / "books"
BOOK_SPLITS = ("first", "second", "third")
SCHEMES = (*BOOK_SPLITS, "alternate")
HOLDOUT = ("away", "size")
JOINT = ("raw", "once", "twice")


def priority(salt: str, token: str) -> bytes:
    """Select an order independently of the textual observations."""
    return sha256(f"origin-{salt}/{token}".encode()).digest()


def books(names: Sequence[str], salt: str) -> list[int]:
    """Choose whole books totaling exactly half of the training rows, rounded down."""
    counts = Counter(names)
    half = len(names) // 2
    options: dict[int, tuple[str, ...]] = {0: ()}
    for key in sorted(counts, key=lambda k: priority(salt, k)):
        n = counts[key]
        for size in sorted(options, reverse=True):
            if size + n <= half and size + n not in options:
                options[size + n] = (*options[size], key)
        if half in options:
            break
    picked = set(options[half])
    return [int(name not in picked) for name in names]


def prune(side: list[int], salt: str) -> list[int]:
    """Mark surplus observations as voting only, retaining equal discovery counts."""
    n = len(side) // 2
    if side.count(0) != n:
        raise ValueError("Expected the left group to have half the observations")
    result = side.copy()
    if len(side) % 2:
        remove = min(
            (i for i, s in enumerate(side) if s == 1),
            key=lambda i: priority(salt, str(i)),
        )
        result[remove] = 2
    return result


def partitions(names: Sequence[str]) -> dict[str, list[int]]:
    """Repeat an exact balance across three divisions and an adjacent-row split."""
    result = {salt: prune(books(names, salt), salt) for salt in BOOK_SPLITS}
    result["alternate"] = prune([1 - i % 2 for i in range(len(names))], "alternate")
    return result


def prepare(dest: Path = DATA) -> Path:
    """Keep only ranks and group assignments, with all names outside the writer."""
    names = [r.ref.book for r in rows("train", ("asv",))]
    distinct = list(dict.fromkeys(names))
    labels = [distinct.index(v) for v in names]
    original_order = sorted(range(len(names)), key=lambda i: priority("remove", str(i)))
    planned = partitions(names)
    dest.mkdir(parents=True, exist_ok=True)
    p = dest / "groups.tsv"
    with p.open("w", encoding="utf-8") as f:
        for row in zip(labels, original_order, *planned.values(), strict=True):
            print(*row, sep="\t", file=f)
    return p


if __name__ == "__main__":
    prepare()
