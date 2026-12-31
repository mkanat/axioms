"""Look for two capitalized Collections separated by another recurring position."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.learn import STOP, sample
from ai.training.paragraph_facts.placements import starts_name
from ai.training.paragraph_facts.transfer.discover import (
    FOLDER,
    Basis,
    capitals,
    rules,
    skip,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

SOURCE = FOLDER / "pairs.tsv"
type Neighbors = tuple[str, str, str]


def counterpart(words: list[str], end: int) -> tuple[str, str] | None:
    """After a name observe the symbol and the immediately following capital run."""
    if end + 1 >= len(words) or words[end] in STOP or not starts_name(words[end + 1]):
        return None
    other, _ = capitals(words, end + 1)
    return words[end].casefold(), other


def neighbors(words: list[str], left: str) -> Iterator[Neighbors]:
    """Start at the learned lowercase predecessor of the first name."""
    for j in range(len(words) - 3):
        if words[j] != left or not starts_name(words[j + 1]):
            continue
        first, end = capitals(words, j + 1)
        pair = counterpart(words, end)
        if pair:
            yield first, *pair


def harvest() -> None:
    """Write each distinct observation once per supporting discovery document."""
    basis = Basis.inferred(rules())
    pages = sample(Articles("train"), skip(), 1)
    probe = basis.left + " "
    n = total = 0
    FOLDER.mkdir(parents=True, exist_ok=True)
    with SOURCE.open("w", encoding="utf-8") as target:
        for n, rows in enumerate(pages, 1):
            seen: set[Neighbors] = set()
            for row in rows:
                if probe in row:
                    seen.update(neighbors(row.split(), basis.left))
            # Sorting removes any dependence on Python hash randomization.
            for key in sorted(seen):
                print(n, *key, sep="\t", file=target)
            total += len(seen)
            if n % 500_000 == 0:
                print(n, total, flush=True)
    print("pages", n, "observations", total)


if __name__ == "__main__":
    harvest()
