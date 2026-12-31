"""Small, inspectable count tables for independent reproduction."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.prompts.source import HERE

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

REPORTS = HERE / "tables"
type Tag = tuple[str, ...]
type Totals = dict[Tag, Counter[str]]


def tsv(path: Path, columns: Tag, rows: Iterable[Iterable[object]]) -> None:
    """Never silently alter a value containing a tab or a newline."""
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8") as out:
        print(*columns, file=out, sep="\t")
        for row in rows:
            fields = tuple(map(str, row))
            if len(fields) != len(columns) or any(
                set(x) & set("\t\n\r") for x in fields
            ):
                raise ValueError((columns, fields))
            print(*fields, file=out, sep="\t")


class Table:
    """Ordered dimensions and count names, with explicit zero entries."""

    def __init__(self, *columns: str) -> None:
        """Keep named rows comparable even when none of the entries hit."""
        self.columns = columns
        self.counts: Totals = {}
        self.labels: dict[str, None] = {}

    def add(self, row: Tag, **values: int) -> None:
        """Count observed events in one or more nonexclusive columns."""
        if len(row) != len(self.columns) or any(k in self.columns for k in values):
            raise ValueError((self.columns, row, values))
        self.counts.setdefault(row, Counter()).update(values)
        for k in values:
            self.labels.setdefault(k, None)

    def rows(self) -> Iterator[tuple[str | int, ...]]:
        """Return raw counts in the same order as the header."""
        for label, record in sorted(self.counts.items()):
            yield (*label, *(record[k] for k in self.labels))

    def save(self, dest: Path, name: str) -> None:
        """Preserve the integer denominators and stable row order."""
        tsv(dest / (name + ".tsv"), (*self.columns, *self.labels), self.rows())
