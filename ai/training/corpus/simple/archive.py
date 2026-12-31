"""Save numeric topic evidence so the study can outlive rotating metadata dumps."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.simple.pair import entities, exact_titles
from ai.training.corpus.simple.source import DEST, assignments

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.simple.source import Properties


def rows(
    simple: set[int], nominal: set[int], props: Properties, raw: Path
) -> Iterator[tuple[int, int, int, int]]:
    """Preserve all Simple items and all English mappings relevant to either title or item."""
    counts = Counter(props.entities.values())
    wanted = {q for s, q in props.entities.items() if s in simple}
    if any(counts[q] != 1 for q in wanted):
        raise ValueError("This archive needs unique Simple items")
    wanted.update(q for page, q in entities(raw) if page in nominal)
    english: dict[int, list[int]] = defaultdict(list)
    for page, q in entities(raw):
        if q in wanted:
            english[q].append(page)
    for values in english.values():
        values.sort(reverse=True)
    for s in sorted(simple):
        q = props.entities.get(s, 0)
        page = english[q].pop() if english.get(q) else 0
        yield s, page, q, int(s in props.ambiguous)
    for q in sorted(english):
        for page in sorted(english[q]):
            yield 0, page, q, 0


def make(path: Path) -> None:
    """Include editorial disambiguation flags and IDs alone."""
    simple, nominal = exact_titles(DEST)
    contents = rows(
        set(simple), set(nominal.values()), assignments(), ROOT / "descriptions"
    )
    with path.open("w", encoding="ascii", newline="\n") as out:
        for row in contents:
            out.write("\t".join(map(str, row)) + "\n")


if __name__ == "__main__":
    make(DEST / "roster.tsv")
