"""Check article separation and remove exact paragraph reuse before scoring."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.alternates.common import LINKS
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.alternates.terms import Term


def repeats(split: str) -> set[int]:
    """Skip complete training repeats and, for test, development repeats."""
    with (LINKS / f"{split}.repeats.tsv").open(encoding="ascii") as f:
        return {int(line.split()[0]) for line in f}


def pages(split: str) -> set[int]:
    """Recover article IDs solely to verify disjoint partitions."""
    with (LINKS / f"{split}.ids").open(encoding="ascii") as ids:
        return {int(page) for page in ids}


def disjoint(split: str) -> None:
    """Reject any reused source page across the two snapshots."""
    sources = pages(split)
    if not sources.isdisjoint(Articles("train").ids):
        raise ValueError("Overlapping training and scoring pages")
    if split == "test" and not sources.isdisjoint(pages("dev")):
        raise ValueError("Overlapping development and test pages")
    print(
        split, len(sources), "distinct page IDs", len(repeats(split)), "repeated rows"
    )


class Occurrences:
    """Locate every exact recipient, preserving overlapping alternatives."""

    def __init__(self, forms: list[Term], recipients: Iterable[int]) -> None:
        """Index by the first symbol without reading any links."""
        self.units: dict[tuple[str, ...], int] = {}
        self.widths: dict[str, set[int]] = defaultdict(set)
        for u in recipients:
            words = tuple(forms[u].text.split())
            self.units[words] = u
            self.widths[words[0]].add(len(words))

    def locate(self, tokens: list[str]) -> Iterator[tuple[int, int, int]]:
        """Return the inventory number, start and exclusive stop."""
        for i, word in enumerate(tokens):
            if word not in self.widths:
                continue
            for width in self.widths[word]:
                stop = i + width
                if stop > len(tokens):
                    continue
                u = self.units.get(tuple(tokens[i:stop]))
                if u is not None:
                    yield u, i, stop
