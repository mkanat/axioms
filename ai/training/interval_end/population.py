"""Reserve complete books and enumerate visible requests independently of their answers."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.overlap import excluded
from ai.training.interval_end.collect import PG, books, training
from ai.training.interval_end.roles import LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.completion.index import Index


def selection(panel: str) -> list[str]:
    """Use the screened PG development panel or untouched books after B."""
    measured = books()
    if panel == "dev":
        omit = excluded(panel)
        return [
            name for split, name, *_ in measured if split == panel and name not in omit
        ]
    if panel not in {"primary", "repeat"}:
        raise ValueError("Unknown evaluation panel")
    pool = [name for split, name, *_ in measured if split == "train"][len(training()) :]
    order = sorted(
        pool, key=lambda s: hashlib.sha256(("Interval test/" + s).encode()).digest()
    )
    return order[:256] if panel == "primary" else order[256:512]


class Document(NamedTuple):
    """All coordinates use zero-based paragraph numbers and numbers of visible tokens."""

    name: str
    rows: list[list[int]]
    alphabetic: list[list[bool]]

    def requests(self) -> Iterator[tuple[int, int, list[int]]]:
        """Supply the writer with the visible Masses alone."""
        for row, bits in enumerate(self.alphabetic):
            ids = self.rows[row]
            for p in range(4, len(bits) + 1):
                if bits[p - 1]:
                    yield row, p, ids[max(0, p - LIMIT - 1) : p]


def lines(name: str) -> list[str]:
    """Keep original spellings for displaying an example or comparing across books."""
    return (PG / "parts" / name).read_text(encoding="utf-8").splitlines()


def document(table: Index, name: str) -> Document:
    """Map each token to its B spelling, retaining letter status even if unseen."""
    rows = []
    letters = []
    for line in lines(name):
        tokens = line.casefold().split()
        rows.append([table.ids.get(w, -1) for w in tokens])
        letters.append([t.isalpha() for t in tokens])
    return Document(name, rows, letters)
